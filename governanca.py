import re
import json
import csv
import os
import hashlib
from datetime import datetime, timedelta

VERSAO_PROMPT = "V3_FEW_SHOT_GOVERNANCA_1.0"
MODELO_HOMOLOGADO = "llama3.2"
TEMPERATURA = 0.1
DIAS_RETENCAO_LOG = 90
ARQUIVO_AUDITORIA = "auditoria_piloto_avancado.csv"

# Controle de acesso (RBAC simples para os 5 atendentes do piloto)
ATENDENTES_AUTORIZADOS = [
    "atendente_01 (Ana)",
    "atendente_02 (Carlos)",
    "atendente_03 (Mariana)",
    "atendente_04 (Rafael)",
    "atendente_05 (Juliana)"
]

# Palavras-chave que indicam dados sensíveis (saúde/laudos) — bloqueiam envio ao LLM
TERMOS_SENSIVEIS_SAUDE = [
    r"\batestado\b", r"\blaudo\b", r"\bcid\b", r"\bdoença\b",
    r"\binternação\b", r"\bpsiquiátrico\b", r"\bdepressão\b", r"\bhospital\b"
]


def minimizar_e_anonimizar(texto: str) -> tuple[str, list[str]]:
    """
    Remove dados pessoais identificáveis (PII) antes de enviar ao modelo (LGPD).
    Retorna o texto mascarado e a lista de tipos de dados ocultados.
    """
    mascarados = []
    texto_limpo = texto

    # CPF (000.000.000-00 ou 11 dígitos seguidos)
    if re.search(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", texto_limpo):
        texto_limpo = re.sub(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "[CPF_OCULTO]", texto_limpo)
        mascarados.append("CPF")

    # E-mail
    if re.search(r"[\w\.-]+@[\w\.-]+\.\w+", texto_limpo):
        texto_limpo = re.sub(r"[\w\.-]+@[\w\.-]+\.\w+", "[EMAIL_OCULTO]", texto_limpo)
        mascarados.append("E-mail")

    # Telefone / Celular
    if re.search(r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}", texto_limpo):
        texto_limpo = re.sub(r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}", "[TELEFONE_OCULTO]", texto_limpo)
        mascarados.append("Telefone")

    # RA / Matrícula (ex: RA 123456 ou matrícula 20261234)
    if re.search(r"\b(?:ra|matr[ií]cula)\s*:?\s*\d{5,12}\b", texto_limpo, flags=re.IGNORECASE):
        texto_limpo = re.sub(
            r"\b(?:ra|matr[ií]cula)\s*:?\s*\d{5,12}\b",
            "[MATRICULA_OCULTA]",
            texto_limpo,
            flags=re.IGNORECASE
        )
        mascarados.append("RA/Matrícula")

    return texto_limpo, mascarados


def contem_dado_sensivel_saude(texto: str) -> bool:
    """Detecta menções a saúde/laudos para impedir processamento por IA."""
    for padrao in TERMOS_SENSIVEIS_SAUDE:
        if re.search(padrao, texto, flags=re.IGNORECASE):
            return True
    return False


def aplicar_travas_institucionais(dados_ia: dict) -> dict:
    """
    Trava programática (hard-coded):
    Categorias sensíveis (Notas ou Bolsas) NUNCA podem dispensar revisão humana.
    """
    categoria = dados_ia.get("categoria", "")
    if categoria in ["Acadêmico/Notas", "Financeiro/Bolsas"]:
        dados_ia["exige_revisao_humana"] = True
        dados_ia["trava_aplicada"] = "BLOQUEIO_DECISAO_AUTOMATICA (Nota/Bolsa)"
    else:
        dados_ia["trava_aplicada"] = "Nenhuma"
    return dados_ia


def registrar_auditoria(registro: dict):
    """Salva log auditável com metadados de governança e aplica política de retenção."""
    campos = [
        "timestamp", "atendente", "versao_prompt", "modelo", "temperatura",
        "dados_mascarados", "bloqueio_lgpd", "categoria_ia", "categoria_final_humana",
        "concordancia_ia", "houve_alucinacao", "trava_aplicada", "texto_anonimizado",
        "resposta_final_aprovada"
    ]

    arquivo_existe = os.path.isfile(ARQUIVO_AUDITORIA)
    with open(ARQUIVO_AUDITORIA, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=campos, delimiter=";")
        if not arquivo_existe:
            writer.writeheader()
        writer.writerow(registro)

    aplicar_expurgo_retencao()


def aplicar_expurgo_retencao():
    """Anonimiza payloads com mais de 90 dias (política de retenção LGPD)."""
    if not os.path.isfile(ARQUIVO_AUDITORIA):
        return

    limite = datetime.now() - timedelta(days=DIAS_RETENCAO_LOG)
    linhas_atualizadas = []

    with open(ARQUIVO_AUDITORIA, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        campos = reader.fieldnames
        for row in reader:
            try:
                dt = datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")
                if dt < limite:
                    row["texto_anonimizado"] = "[EXPURGADO_POLITICA_90_DIAS]"
                    row["resposta_final_aprovada"] = "[EXPURGADO_POLITICA_90_DIAS]"
            except ValueError:
                pass
            linhas_atualizadas.append(row)

    with open(ARQUIVO_AUDITORIA, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=campos, delimiter=";")
        writer.writeheader()
        writer.writerows(linhas_atualizadas)


def verificar_kill_switch() -> dict:
    """
    Avalia métricas do piloto contra os critérios de interrupção:
    - Erro de classificação > 20% (concordância < 80%)
    - Qualquer alucinação factual registrada (> 0)
    """
    if not os.path.isfile(ARQUIVO_AUDITORIA):
        return {"status": "SEM_DADOS", "total": 0, "mensagem": "Nenhum atendimento auditado ainda."}

    with open(ARQUIVO_AUDITORIA, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, delimiter=";"))

    total = len(rows)
    if total == 0:
        return {"status": "SEM_DADOS", "total": 0, "mensagem": "Nenhum atendimento auditado ainda."}

    concordancias = sum(1 for r in rows if r.get("concordancia_ia") == "Sim")
    alucinacoes = sum(1 for r in rows if r.get("houve_alucinacao") == "Sim")
    taxa_acerto = (concordancias / total) * 100

    alertas = []
    if alucinacoes > 0:
        alertas.append(f"CRÍTICO: {alucinacoes} alucinação(ões) factual(is) detectada(s)!")
    if total >= 5 and taxa_acerto < 80.0:
        alertas.append(f"ALERTA: Taxa de concordância ({taxa_acerto:.1f}%) abaixo do limite mínimo de 80%!")

    status = "INTERROMPER_PILOTO" if alertas else "OPERACAO_NORMAL"
    return {
        "status": status,
        "total": total,
        "taxa_acerto": round(taxa_acerto, 1),
        "alucinacoes": alucinacoes,
        "alertas": alertas
    }