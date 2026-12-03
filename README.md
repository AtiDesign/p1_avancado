# p1_avancado
sistema de triagem e atendimento estudantil

# P1 — Nível Avançado: Riscos, Governança e Recomendação Final

Consolidação executiva para avaliação de implantação institucional de um copiloto de triagem e atendimento estudantil baseado em Modelos de Linguagem (LLMs), integrando análise de riscos éticos, legais e operacionais, medidas concretas de mitigação implementadas em código (`governanca.py` e `app_piloto_avancado.py`), classificação final por funcionalidade e especificação de piloto controlado de baixo risco.

---

## 1. Análise de Riscos (Éticos, Legais e Operacionais) e Controles Concretos

Para viabilizar uma eventual adoção institucional sem expor estudantes ou a instituição a passivos operacionais e jurídicos, foram mapeados os principais riscos e suas respectivas salvaguardas técnicas:

| Dimensão / Risco | Impacto no Contexto Estudantil | Medida Concreta de Mitigação e Controle Técnico |
| :--- | :--- | :--- |
| **Dados Pessoais e Finalidade (LGPD)** | Estudantes inserem CPF, RA/matrícula, e-mail e telefone no texto livre, violando a minimização de dados caso enviados integralmente ao modelo. | **Pipeline prévio de anonimização (`minimizar_e_anonimizar`):** expressão regular (Regex) substitui automaticamente CPF, RA, e-mail e telefone por *tokens* neutros (`[CPF_OCULTO]`, `[MATRICULA_OCULTA]`, `[EMAIL_OCULTO]`, `[TELEFONE_OCULTO]`) antes de qualquer chamada ao LLM. |
| **Dados Sensíveis (Saúde e Vulnerabilidade)** | Mensagens relatando internações, laudos médicos ou CID para abono de faltas constituem dados pessoais sensíveis de alto risco. | **Bloqueio preventivo antes da IA (`contem_dado_sensivel_saude`):** intercepta termos médicos/sigilosos na entrada, impede o envio ao modelo e desvia o chamado diretamente para fila sigilosa da Secretaria Acadêmica. |
| **Envio a Provedores Externos de IA** | Uso de APIs públicas em nuvem pode resultar em retenção externa de dados institucionais ou treinamento não autorizado de modelos de terceiros. | **Execução local / infraestrutura privada institucional:** processamento executado via **Ollama (`llama3.2`)** em ambiente controlado, sem tráfego de dados estudantis para servidores externos públicos. |
| **Armazenamento, Retenção e Acesso Indevido** | Acúmulo indefinido de logs de triagem e acesso irrestrito por outros setores expõem o histórico acadêmico dos alunos. | **Controle de acesso (RBAC) e expurgo automático:** acesso restrito aos 5 atendentes homologados no piloto e rotina (`aplicar_expurgo_retencao`) que substitui automaticamente payloads auditados com mais de **90 dias** por `[EXPURGADO_POLITICA_90_DIAS]`. |
| **Viés no Tratamento dos Estudantes** | Respostas ou prioridades distintas conforme a norma culta, erros de digitação ou carga emocional da escrita do estudante. | **Critérios objetivos no prompt (`V3`) + auditoria amostral:** priorização vinculada exclusivamente a prazos e bloqueios factuais, acompanhada de auditoria semanal por perfil de demanda. |
| **Respostas Incorretas como Fatos (Alucinação e Viés de Ancoragem)** | Nos testes experimentais, observou-se tanto variação entre versões (`V1`–`V3`) quanto **ancoragem excessiva no *few-shot*** (ex.: no teste de urgência de prova com erro 500, o modelo repetiu a pergunta padrão do Exemplo A pedindo qual sistema estava falhando). | **Proibição de envio automático + validação humana obrigatória:** o botão de envio permanece bloqueado até o atendente revisar o texto, corrigir eventuais falhas e marcar a declaração de responsabilidade institucional. |
| **Automação de Decisões Acadêmicas e Financeiras** | Permitir que um modelo probabilístico decida sobre revisão de notas ou concessão/manutenção de bolsas compromete a isonomia e o regimento interno. | **Trava programática *hard-coded* (`aplicar_travas_institucionais`):** qualquer chamado classificado em `Acadêmico/Notas` ou `Financeiro/Bolsas` força `exige_revisao_humana = True` e bloqueia deliberação automática. |
| **Explicabilidade, Responsabilidade e Contestação** | Dificuldade de justificar decisões probabilísticas e definir autoria em caso de orientação incorreta ao estudante. | **Trilha completa de auditoria (`auditoria_piloto_avancado.csv`):** registra timestamp, atendente responsável, versão do prompt (`V3_FEW_SHOT_GOVERNANCA_1.0`), modelo, temperatura (`0.1`), dados ocultados, concordância humana e sinalização de alucinação, além de canal formal de contestação no portal do aluno. |

---

## 2. Recomendação Final por Funcionalidade

Com base nos experimentos quantitativos realizados no Nível Intermediário (`V1`: 67,3% $\rightarrow$ `V2`: 89,8% $\rightarrow$ `V3`: 95,9% de aderência; latência local de `12,3s` a `59,6s` no LLM contra `0,00035s` na regra determinística) e na validação dos controles de governança do Nível Avançado, cada funcionalidade recebe uma recomendação definitiva:

| Funcionalidade Analisada | Classificação Final | Justificativa Sustentada pelas Análises e Testes |
| :--- | :--- | :--- |
| **1. Produção de rascunhos de resposta para apoio ao atendente** | **Usar IA com revisão humana** | A versão `V3` atingiu 100% de JSON válido e respeitou travas de recusa em pedidos sensíveis. Contudo, a ocorrência observada de ancoragem no *few-shot* (repetindo perguntas mesmo quando o erro já foi informado) e a latência de `17s–59s` comprovam que o modelo deve atuar estritamente como **copiloto de retaguarda** revisado antes do envio. |
| **2. Classificação e priorização de mensagens em texto livre** | **Usar IA com revisão humana** | O modelo apresentou alta capacidade para interpretar relatos abertos e multi-assunto (`CT04`), mas ainda superestimou urgências em mensagens ambíguas (`CT03`). Deve operar apenas como sugestão editável na tela do atendente. |
| **3. Encaminhamento de chamados entre setores (Roteamento)** | **Usar solução não baseada em IA** | O teste `CT08` demonstrou que uma regra determinística `IF/ELSE` roteia o chamado em **0,00035 segundos** (mais de 35.000 vezes mais rápida que o LLM) com 100% de previsibilidade e custo zero. |
| **4. Resposta a dúvidas recorrentes padronizadas (FAQ)** | **Usar solução não baseada em IA** | No teste `CT02` (emissão de declaração), o LLM levou até `34,2s` e oscilou a prioridade entre versões (`ALTA` $\rightarrow$ `BAIXA` $\rightarrow$ `MÉDIA`). Uma base de perguntas frequentes (FAQ) ou formulário estruturado resolve essa demanda instantaneamente sem risco de alucinação. |
| **5. Envio automático de respostas ao estudante** | **Não implementar nas condições atuais** | A sensibilidade ao prompt e a possibilidade de rascunhos descontextualizados inviabilizam qualquer comunicação direta da IA com o aluno sem supervisão humana. |
| **6. Decisão sobre notas e benefícios financeiros** | **Não implementar nas condições atuais** | Nos testes (`CT07`), versões iniciais confundiram pedidos de alteração de nota com questões financeiras sob apelo emocional. Decisões acadêmicas e socioeconômicas devem permanecer 100% humanas e regidas por normas matemáticas/regimentais. |

---

## 3. Proposta de Piloto Controlado de Baixo Risco

Os resultados justificam a execução de **um piloto restrito e de baixo risco**, limitado exclusivamente à **triagem assistida e geração de rascunhos em retaguarda (backoffice)**:

* **Funcionalidade escolhida:** Sugestão de categoria, sugestão de prioridade e rascunho inicial de resposta para mensagens abertas não cobertas pelo FAQ institucional.
* **Usuário ou setor envolvido:** **Central de Atendimento ao Estudante (Secretaria Geral)**, restrito a **5 atendentes treinados** sob controle de acesso (RBAC) durante **30 dias**.
* **Dados necessários:** Apenas o texto anonimizado da mensagem do estudante (após remoção automática de CPF, RA, e-mail e telefone) e o catálogo oficial das 5 categorias. Nenhum histórico escolar, dado financeiro ou documento de saúde é enviado ao modelo.
* **Limites de atuação:**
  * Modo estritamente **copiloto interno** (zero contato direto com o estudante);
  * Bloqueio técnico do botão de envio até confirmação explícita do atendente;
  * Bloqueio automático pré-IA para mensagens contendo termos médicos/saúde;
  * Execução exclusiva em infraestrutura local/privada da instituição.
* **Situações que exigem intervenção humana obrigatória:**
  * Qualquer demanda envolvendo **notas, avaliações, bolsas ou descontos** (trava *hard-coded* ativa);
  * Mensagens **ambíguas ou com dados incompletos**;
  * Mensagens interceptadas pelo **filtro LGPD de saúde/laudos** ou que envolvam reclamações formais.
* **Critérios de qualidade (Metas do Piloto):**
  * **Concordância na classificação:** $\ge 90\%$ entre categoria sugerida pela IA e categoria confirmada pelo atendente;
  * **Aproveitamento de rascunhos:** $\ge 70\%$ utilizados com nenhuma ou leve edição;
  * **Alucinação factual:** $0\%$ de informações inventadas enviadas ao aluno (auditado semanalmente);
  * **Latência média:** $\le 10$ segundos por triagem em servidor institucional dedicado.
* **Critérios para interromper o piloto imediatamente (*Kill Switch*):**
  * Detecção de **qualquer alucinação factual crítica (`alucinacoes > 0`)** ou vazamento de dado pessoal/sensível — mecanismo validado funcionalmente no protótipo (`KILL SWITCH ACIONADO — INTERROMPER PILOTO`)[cite: 3, 4];
  * Queda da taxa de concordância de classificação para **menos de 80%** na semana;
  * Constatação de aprovação automática sem leitura crítica por parte dos atendentes.
* **Condições mínimas para eventual expansão:**
  1. Conclusão dos 30 dias de piloto cumprindo todas as metas de qualidade sem acionamento do *Kill Switch*;
  2. Disponibilização de servidor institucional com GPU dedicada para reduzir o tempo de resposta abaixo de 5 segundos (superando os `17s–59s` observados em CPU local);
  3. Parecer favorável do Encarregado de Proteção de Dados (DPO) sobre os logs de anonimização e expurgo de 90 dias;
  4. Capacitação obrigatória dos novos operadores antes da ampliação de acesso.

---

## 4. Síntese para Tomada de Decisão da Direção

* **O que testar:** Piloto de 30 dias com 5 atendentes internos utilizando o **Prompt V3 com Governança** em servidor privado para sugerir categoria, prioridade e rascunho de resposta em mensagens abertas.
* **O que modificar:** Manter ativo o filtro automático de **anonimização LGPD**, migrar para **GPU dedicada** para reduzir a latência e calibrar os exemplos *few-shot* para evitar repetição mecânica de perguntas.
* **O que manter sob responsabilidade humana:** A **revisão e aprovação final** de 100% das respostas, o tratamento de **mensagens sensíveis de saúde** e toda **deliberação sobre notas e benefícios financeiros**.
* **O que não implementar:** **Envio automático sem revisão humana**, **uso de IA para roteamento de filas** (substituído por regras `IF/ELSE`), **uso de IA para dúvidas simples de FAQ** e **automação de decisões acadêmicas ou financeiras**.

---

## 5. Estrutura dos Arquivos e Execução do Protótipo Avançado

### Arquivos do Módulo
* `governanca.py`: Implementa anonimização de PII (Regex), bloqueio LGPD de termos de saúde, trava *hard-coded* para notas/bolsas, auditoria em CSV, política de retenção de 90 dias e monitoramento do *Kill Switch*.
* `app_piloto_avancado.py`: Interface gráfica (`Tkinter`) do piloto controlado com controle de acesso (RBAC), visualização do payload anonimizado, revisão humana obrigatória e painel de monitoramento.
* `auditoria_piloto_avancado.csv`: Registro auditável gerado automaticamente a cada atendimento aprovado.

### Como Executar
1. Certifique-se de que o **Ollama** esteja em execução com o modelo `llama3.2`:
   ```bash
   ollama pull llama3.2
   pip install ollama
   ```
2. Execute a aplicação do piloto controlado no VS Code:
   ```bash
   python app_piloto_avancado.py
   ```
3. Utilize os botões superiores (**Teste PII**, **Teste LGPD Saúde**, **Teste Urgência Prova**) para validar o mascaramento de dados pessoais, o bloqueio preventivo de dados sensíveis, a revisão humana obrigatória e o acionamento do **Kill Switch**.

## 6. Vídeo e repositório
### Vídeo
1. https://www.youtube.com/watch?v=4vyzt9EDjJ4
### Arquivos GitHub
1. https://github.com/AtiDesign/p1_avancado
2. https://github.com/AtiDesign/p1_avancado/blob/main/README.md
3. https://github.com/AtiDesign/p1_avancado/blob/main/memorando_tecnico.md
4. https://github.com/AtiDesign/p1_avancado/releases/tag/vv01
### Arquivos GitHub básico e intermediário
1. https://github.com/AtiDesign/p1_basico/blob/main/README.md
2. https://github.com/AtiDesign/p1_intermediario/blob/main/README.md