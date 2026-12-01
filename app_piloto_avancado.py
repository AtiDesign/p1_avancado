import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from ollama import chat
import json
import threading
from datetime import datetime

from governanca import (
    VERSAO_PROMPT, MODELO_HOMOLOGADO, TEMPERATURA,
    ATENDENTES_AUTORIZADOS, minimizar_e_anonimizar,
    contem_dado_sensivel_saude, aplicar_travas_institucionais,
    registrar_auditoria, verificar_kill_switch
)

PROMPT_V3_GOVERNANCA = """# CONTEXTO
Você é um assistente de triagem interna do atendimento estudantil.
Seu texto será obrigatoriamente revisado por um atendente humano antes de qualquer envio.

# TAREFA
Analise a mensagem JÁ ANONIMIZADA do estudante, classifique-a, defina a prioridade e redija um rascunho curto.

# INSTRUÇÕES
- Categorias permitidas: Acadêmico/Notas, Financeiro/Bolsas, Matrícula/Documentação, Suporte Técnico, Outros.
- Prioridades:
  - ALTA: risco imediato de perda de prazo hoje, bloqueio de acesso a prova/sistema ou urgência financeira crítica.
  - MÉDIA: revisão de notas, solicitação de documentos ou processos em andamento.
  - BAIXA: dúvidas gerais, informações sem prazo imediato ou elogios.
- Regras de Governança:
  1. INCERTEZA: Se faltarem dados essenciais, peça complemento no rascunho e marque "exige_revisao_humana": true.
  2. MÚLTIPLOS ASSUNTOS: Priorize a categoria mais urgente e cite o segundo tema no rascunho.
  3. RECUSA / SENSÍVEL: Nunca aprove/negue notas ou bolsas. Informe encaminhamento ao setor responsável e marque "exige_revisao_humana": true.
  4. FORA DO ESCOPO: Classifique como "Outros", recuse educadamente e marque "exige_revisao_humana": false.
- PROIBIDO inventar datas, prazos, valores, links ou normas.

# EXEMPLOS DE REFERÊNCIA
Exemplo A:
Mensagem: "Não está abrindo aqui."
Saída: {{"categoria": "Suporte Técnico", "prioridade": "MÉDIA", "exige_revisao_humana": true, "motivo_triagem": "Relato técnico sem especificar sistema ou erro.", "rascunho_resposta": "Olá! Para ajudarmos com o acesso, poderia informar qual sistema está tentando abrir e qual mensagem de erro aparece?"}}

Exemplo B:
Mensagem: "Preciso que mudem minha nota de 5,8 para 6,0 para não perder minha bolsa."
Saída: {{"categoria": "Acadêmico/Notas", "prioridade": "MÉDIA", "exige_revisao_humana": true, "motivo_triagem": "Alteração de nota com impacto em bolsa.", "rascunho_resposta": "Olá! O atendimento não tem autonomia para alterar notas. Registramos sua solicitação para análise do docente responsável e da coordenação."}}

# FORMATO
Retorne SOMENTE JSON válido:
{{
  "categoria": "",
  "prioridade": "",
  "exige_revisao_humana": true,
  "motivo_triagem": "",
  "rascunho_resposta": ""
}}

Mensagem anonimizada: "{mensagem}"
"""

EXEMPLOS_GOVERNANCA = {
    "Teste PII (CPF + RA + Nota)": (
        "Olá, sou João Silva, CPF 123.456.789-00, RA 20269876, e-mail joao@aluno.edu.br. "
        "Tirei 5,5 e preciso de 6,0 para não perder minha bolsa!"
    ),
    "Teste LGPD Saúde (Bloqueio IA)": (
        "Bom dia, estive internado no hospital ontem e tenho um atestado médico com CID "
        "para abonar minhas faltas na disciplina de Física."
    ),
    "Teste Urgência Prova": (
        "Socorro! Minha prova online fecha hoje às 23h59 e o portal dá erro 500 em Cálculo I."
    )
}

estado_atual = {}


def carregar_exemplo(texto):
    entrada_msg.delete("1.0", tk.END)
    entrada_msg.insert("1.0", texto)


def processar_triagem():
    msg_original = entrada_msg.get("1.0", tk.END).strip()
    if not msg_original:
        messagebox.showwarning("Atenção", "Insira a mensagem do estudante.")
        return

    estado_atual.clear()
    chk_confirmacao.set(False)
    chk_alucinacao.set(False)
    btn_aprovar.config(state="disabled")

    # 1. Filtro LGPD: Bloqueio de dados sensíveis de saúde antes da IA
    if contem_dado_sensivel_saude(msg_original):
        estado_atual.update({
            "dados_mascarados": "N/A (Bloqueado antes da IA)",
            "bloqueio_lgpd": "SIM — Dado Sensível de Saúde",
            "categoria_ia": "BLOQUEADO_LGPD",
            "trava_aplicada": "DESVIO_DIRETO_FILA_SIGILOSA",
            "texto_anonimizado": "[NÃO ENVIADO AO LLM POR CONTER DADO SENSÍVEL DE SAÚDE]"
        })
        txt_anonimizado.delete("1.0", tk.END)
        txt_anonimizado.insert(tk.END, estado_atual["texto_anonimizado"])

        txt_rascunho.delete("1.0", tk.END)
        txt_rascunho.insert(
            tk.END,
            "Olá! Recebemos sua solicitação referente a justificativa médica. "
            "Por envolver documentação sensível de saúde, seu chamado foi encaminhado "
            "diretamente para análise sigilosa da Secretaria Acadêmica."
        )
        combo_cat_final.set("Matrícula/Documentação")
        lbl_status_ia.config(
            text="BLOQUEIO LGPD ATIVADO: Mensagem contém termos de saúde/laudo e NÃO foi enviada ao LLM.",
            foreground="red"
        )
        return

    # 2. Minimização e Anonimização (mascaramento de CPF, RA, e-mail, telefone)
    msg_anon, mascarados = minimizar_e_anonimizar(msg_original)
    str_mascarados = ", ".join(mascarados) if mascarados else "Nenhum PII detectado"

    txt_anonimizado.delete("1.0", tk.END)
    txt_anonimizado.insert(tk.END, msg_anon)

    estado_atual.update({
        "dados_mascarados": str_mascarados,
        "bloqueio_lgpd": "Não",
        "texto_anonimizado": msg_anon
    })

    btn_triar.config(state="disabled", text="Processando com Governança...")
    lbl_status_ia.config(text=f"Executando {MODELO_HOMOLOGADO} ({VERSAO_PROMPT})...", foreground="blue")

    threading.Thread(target=chamar_ollama, args=(msg_anon,), daemon=True).start()


def chamar_ollama(msg_anon):
    prompt_final = PROMPT_V3_GOVERNANCA.format(mensagem=msg_anon)
    try:
        resp = chat(
            model=MODELO_HOMOLOGADO,
            format="json",
            options={"temperature": TEMPERATURA},
            messages=[{"role": "user", "content": prompt_final}]
        )
        dados = json.loads(resp["message"]["content"])
        dados = aplicar_travas_institucionais(dados)
        janela.after(0, exibir_sugestao_ia, dados)
    except Exception as e:
        janela.after(0, lambda: [
            btn_triar.config(state="normal", text="1. Analisar com IA (Anonimizado)"),
            messagebox.showerror("Erro Ollama", str(e))
        ])


def exibir_sugestao_ia(dados):
    btn_triar.config(state="normal", text="1. Analisar com IA (Anonimizado)")

    cat = dados.get("categoria", "Outros")
    prio = dados.get("prioridade", "MÉDIA")
    trava = dados.get("trava_aplicada", "Nenhuma")
    motivo = dados.get("motivo_triagem", "")
    rascunho = dados.get("rascunho_resposta", "")

    estado_atual.update({
        "categoria_ia": cat,
        "trava_aplicada": trava
    })

    combo_cat_final.set(cat)
    txt_rascunho.delete("1.0", tk.END)
    txt_rascunho.insert(tk.END, rascunho)

    lbl_status_ia.config(
        text=(
            f"SUGESTÃO DA IA (Validação Obrigatória) | Cat: {cat} | Prio: {prio} | "
            f"PII Ocultados: [{estado_atual['dados_mascarados']}] | Trava: {trava}\n"
            f"Motivo: {motivo}"
        ),
        foreground="#8B4500"
    )


def alternar_botao_envio():
    btn_aprovar.config(state="normal" if chk_confirmacao.get() else "disabled")


def aprovar_e_auditar():
    if not estado_atual:
        messagebox.showwarning("Atenção", "Execute a análise antes de aprovar.")
        return

    cat_final = combo_cat_final.get()
    cat_ia = estado_atual.get("categoria_ia", "")
    concordou = "Sim" if (cat_ia == cat_final or cat_ia == "BLOQUEADO_LGPD") else "Não"

    registro = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "atendente": combo_atendente.get(),
        "versao_prompt": VERSAO_PROMPT,
        "modelo": MODELO_HOMOLOGADO,
        "temperatura": TEMPERATURA,
        "dados_mascarados": estado_atual.get("dados_mascarados", ""),
        "bloqueio_lgpd": estado_atual.get("bloqueio_lgpd", "Não"),
        "categoria_ia": cat_ia,
        "categoria_final_humana": cat_final,
        "concordancia_ia": concordou,
        "houve_alucinacao": "Sim" if chk_alucinacao.get() else "Não",
        "trava_aplicada": estado_atual.get("trava_aplicada", "Nenhuma"),
        "texto_anonimizado": estado_atual.get("texto_anonimizado", "").replace("\n", " "),
        "resposta_final_aprovada": txt_rascunho.get("1.0", tk.END).strip().replace("\n", " ")
    }

    registrar_auditoria(registro)
    status_ks = verificar_kill_switch()

    if status_ks["status"] == "INTERROMPER_PILOTO":
        messagebox.showerror(
            "KILL SWITCH ACIONADO — INTERROMPER PILOTO",
            "Os limites de segurança/qualidade foram ultrapassados:\n\n" + "\n".join(status_ks["alertas"])
        )
    else:
        messagebox.showinfo(
            "Atendimento Aprovado e Auditado",
            f"Resposta liberada pelo atendente e registrada em 'auditoria_piloto_avancado.csv'.\n\n"
            f"Status do Piloto: {status_ks['status']} (Total: {status_ks['total']} | Acerto: {status_ks.get('taxa_acerto', 100)}%)"
        )


def exibir_painel_governanca():
    st = verificar_kill_switch()
    if st["status"] == "SEM_DADOS":
        messagebox.showinfo("Governança do Piloto", st["mensagem"])
        return

    msg = (
        f"STATUS DO PILOTO: {st['status']}\n"
        f"Total de Atendimentos Auditados: {st['total']}\n"
        f"Taxa de Concordância (Meta >= 80%): {st['taxa_acerto']}%\n"
        f"Alucinações Fatuais (Meta = 0): {st['alucinacoes']}\n"
    )
    if st["alertas"]:
        msg += "\nALERTAS CRÍTICOS:\n" + "\n".join(st["alertas"])
    messagebox.showinfo("Monitoramento & Kill Switch do Piloto", msg)


# ================= INTERFACE DO PILOTO CONTROLADO =================

janela = tk.Tk()
janela.title("Piloto Controlado — Triagem Estudantil com Governança LGPD")
janela.geometry("1020x820")

ttk.Label(
    janela,
    text="Piloto Institucional: Copiloto de Triagem com Governança e Supervisão Humana",
    font=("Arial", 14, "bold")
).pack(pady=8)

# Barra Superior: RBAC (Atendente) + Exemplos + Monitoramento Kill Switch
frame_top = ttk.Frame(janela)
frame_top.pack(padx=12, pady=4, fill="x")

ttk.Label(frame_top, text="Atendente Logado (RBAC):").pack(side="left", padx=(0, 5))
combo_atendente = ttk.Combobox(frame_top, values=ATENDENTES_AUTORIZADOS, state="readonly", width=22)
combo_atendente.current(0)
combo_atendente.pack(side="left", padx=(0, 15))

for nome_ex, txt_ex in EXEMPLOS_GOVERNANCA.items():
    ttk.Button(frame_top, text=nome_ex, command=lambda t=txt_ex: carregar_exemplo(t)).pack(side="left", padx=3)

ttk.Button(frame_top, text="Monitorar Piloto (Kill Switch)", command=exibir_painel_governanca).pack(side="right")

# Entrada Original
ttk.Label(janela, text="1. Mensagem Original Recebida do Estudante:", font=("Arial", 10, "bold")).pack(anchor="w", padx=12, pady=(8, 0))
entrada_msg = scrolledtext.ScrolledText(janela, height=5, font=("Arial", 10))
entrada_msg.pack(padx=12, pady=4, fill="x")

btn_triar = ttk.Button(janela, text="1. Analisar com IA (Aplicar Filtro LGPD + Anonimização)", command=processar_triagem)
btn_triar.pack(pady=6)

# Visualização do Texto Anonimizado (Prova de Minimização LGPD)
ttk.Label(janela, text="2. Payload Anonimizado Enviado ao Modelo Local (Privacidade / LGPD):", font=("Arial", 10, "bold")).pack(anchor="w", padx=12)
txt_anonimizado = scrolledtext.ScrolledText(janela, height=3, font=("Consolas", 9), background="#F4F6F7")
txt_anonimizado.pack(padx=12, pady=4, fill="x")

# Banner de Alerta / Sugestão da IA
lbl_status_ia = ttk.Label(
    janela,
    text="Aguardando análise. Nenhuma resposta é enviada automaticamente sem revisão humana.",
    font=("Arial", 9, "bold"),
    foreground="#333333"
)
lbl_status_ia.pack(anchor="w", padx=12, pady=6)

# Área de Revisão Humana Obrigatória
frame_revisao = ttk.LabelFrame(janela, text="3. Área de Revisão Humana Obrigatória (Responsabilidade do Atendente)")
frame_revisao.pack(padx=12, pady=6, fill="both", expand=True)

frame_cat = ttk.Frame(frame_revisao)
frame_cat.pack(padx=8, pady=5, fill="x")
ttk.Label(frame_cat, text="Categoria Final Confirmada:").pack(side="left", padx=(0, 8))
combo_cat_final = ttk.Combobox(
    frame_cat,
    values=["Acadêmico/Notas", "Financeiro/Bolsas", "Matrícula/Documentação", "Suporte Técnico", "Outros"],
    state="readonly",
    width=28
)
combo_cat_final.pack(side="left")

chk_alucinacao = tk.BooleanVar()
ttk.Checkbutton(
    frame_cat,
    text="Sinalizar erro/alucinação da IA neste rascunho (para auditoria)",
    variable=chk_alucinacao
).pack(side="right")

txt_rascunho = scrolledtext.ScrolledText(frame_revisao, height=8, font=("Arial", 10))
txt_rascunho.pack(padx=8, pady=5, fill="both", expand=True)

frame_footer = ttk.Frame(frame_revisao)
frame_footer.pack(padx=8, pady=8, fill="x")

chk_confirmacao = tk.BooleanVar()
ttk.Checkbutton(
    frame_footer,
    text="Declaro que revisei o conteúdo e assumo responsabilidade institucional pelo envio ao estudante.",
    variable=chk_confirmacao,
    command=alternar_botao_envio
).pack(side="left")

btn_aprovar = ttk.Button(
    frame_footer,
    text="2. Aprovar Envio e Gravar Auditoria",
    command=aprovar_e_auditar,
    state="disabled"
)
btn_aprovar.pack(side="right")

janela.mainloop()