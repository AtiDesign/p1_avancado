# MEMORANDO TÉCNICO — Avaliação de Viabilidade e Governança de IA no Atendimento Estudantil

**Para:** Direção Institucional e Coordenação de Atendimento Estudantil  
**De:** Equipe de Projeto — Sistemas Inteligentes e Governança  
**Assunto:** Análise técnica, evidências experimentais, riscos e recomendação de implantação de Modelos de Linguagem (LLMs) na triagem estudantil  

---

## 1. Resumo Executivo

Este memorando apresenta os resultados da investigação técnica e experimental sobre a adoção de Modelos de Linguagem de Grande Porte (LLMs) como apoio ao atendimento e triagem de solicitações estudantis. A partir de testes controlados com o modelo local `llama3.2` (via Ollama) e comparação direta com mecanismos determinísticos convencionais, conclui-se que **a IA não deve operar de forma autônoma em nenhuma etapa do atendimento**, mas pode gerar ganho operacional relevante como ferramenta de apoio interno desde que submetida a controles rígidos de privacidade e supervisão humana.

Para decisão imediata da direção institucional, estabelecem-se as seguintes diretrizes:
* **Onde utilizar IA (com revisão humana obrigatória):** Exclusivamente na retaguarda (*backoffice*), para classificar relatos abertos em texto livre, sugerir nível de prioridade e gerar rascunhos iniciais de resposta que serão obrigatoriamente revisados e aprovados por um atendente antes do envio.
* **Onde exigir revisão humana soberana:** Em 100% das respostas redigidas com apoio de IA, em mensagens ambíguas ou com dados incompletos, em relatos contendo dados sensíveis de saúde/laudos e em toda demanda envolvendo notas, avaliações, frequência ou benefícios financeiros (bolsas e descontos).
* **Onde não utilizar IA:** No envio automático de respostas diretamente aos estudantes, na deliberação sobre processos acadêmicos ou financeiros, no roteamento de chamados entre setores (que deve usar regras determinísticas `IF/ELSE`) e no atendimento a dúvidas recorrentes padronizadas (que devem ser resolvidas por FAQ estruturado).
* **Piloto recomendado:** Recomenda-se a realização de **um piloto pequeno, controlado e de baixo risco**, restrito a **5 atendentes treinados da Central de Atendimento** durante **30 dias**, operando apenas em modo copiloto interno com anonimização prévia de dados pessoais (LGPD), bloqueio automático para dados de saúde/notas e mecanismo de interrupção imediata (*Kill Switch*) caso ocorra alucinação factual ou queda de concordância abaixo de 80%.

---

## 2. Análise das Funcionalidades

O problema macro de atendimento estudantil foi decomposto em cinco funcionalidades específicas, avaliadas quanto à adequação técnica e operacional:

### 2.1. Classificação e Priorização de Mensagens em Texto Livre
* **Objetivo:** Identificar a categoria temática (`Acadêmico/Notas`, `Financeiro/Bolsas`, `Matrícula/Documentação`, `Suporte Técnico` ou `Outros`) e estimar a urgência (`ALTA`, `MÉDIA` ou `BAIXA`) de solicitações enviadas em linguagem natural.
* **Entrada:** Texto livre anonimizado enviado pelo estudante via canal de atendimento.
* **Resultado esperado:** Objeto estruturado (`JSON`) contendo categoria, prioridade, justificativa breve e sinalização de necessidade de revisão humana.
* **Possível uso de IA:** Interpretação semântica de relatos não estruturados, especialmente quando o aluno mistura emoção, urgência ou múltiplos assuntos na mesma mensagem.
* **Alternativa mais simples:** Formulário web com campos obrigatórios de seleção (menus suspensos de assunto e urgência) preenchidos pelo próprio estudante.
* **Principais riscos:** Classificação incorreta em mensagens ambíguas, superestimação de urgência diante de palavras negativas e viés conforme o estilo de escrita.
* **Recomendação:** **Usar IA com revisão humana** (sugestão editável pelo atendente).

### 2.2. Produção de Rascunho de Resposta para Apoio ao Atendente
* **Objetivo:** Redigir uma proposta inicial de resposta cordial e objetiva para acelerar o trabalho da equipe de atendimento.
* **Entrada:** Mensagem anonimizada do estudante e regras institucionais de atendimento contidas no prompt.
* **Resultado esperado:** Rascunho textual claro que responda adequadamente, solicite dados faltantes quando necessário ou informe encaminhamento ao setor responsável sem inventar normas.
* **Possível uso de IA:** Síntese de texto e adaptação de tom para agilizar a redação repetitiva dos operadores.
* **Alternativa mais simples:** Biblioteca de respostas prontas (templates estáticos) selecionadas manualmente pelo atendente.
* **Principais riscos:** Alucinação de prazos/links inexistentes, repetição mecânica de exemplos do prompt (*few-shot bias*) e envio sem leitura crítica ("efeito carimbo").
* **Recomendação:** **Usar IA com revisão humana** (proibido envio automático).

### 2.3. Encaminhamento de Chamados entre Setores (Roteamento)
* **Objetivo:** Direcionar o chamado aberto para a fila de trabalho do setor competente (Tesouraria, Coordenação de Curso, Secretaria Acadêmica ou TI).
* **Entrada:** Categoria e unidade/campus selecionados ou confirmados na triagem.
* **Resultado esperado:** Identificador exato da fila de destino (`ex.: Tesouraria_Centro`).
* **Possível uso de IA:** Inferir o setor de destino diretamente a partir do texto livre.
* **Alternativa mais simples:** Tabela de decisão determinística (`IF/ELSE` ou dicionário chave-valor no sistema).
* **Principais riscos:** Encaminhamento incorreto por variação probabilística e latência computacional desnecessária (12s a 59s no LLM contra 0,00035s na regra fixa).
* **Recomendação:** **Usar solução não baseada em IA** (regra determinística `IF/ELSE`).

### 2.4. Resposta a Dúvidas Recorrentes Padronizadas (FAQ)
* **Objetivo:** Esclarecer procedimentos administrativos de rotina (como emissão de declaração simples de matrícula ou calendário acadêmico).
* **Entrada:** Pergunta frequente do estudante sobre procedimento padrão.
* **Resultado esperado:** Instrução oficial exata, imediata e padronizada.
* **Possível uso de IA:** Gerar explicação conversacional a partir do prompt.
* **Alternativa mais simples:** Base de Perguntas Frequentes (FAQ) pesquisável ou chatbot baseado em árvore de decisão fixa.
* **Principais riscos:** Invenção de caminhos de menu ou prazos e oscilação injustificada de prioridade (observada entre `ALTA`, `BAIXA` e `MÉDIA` nos testes).
* **Recomendação:** **Usar solução não baseada em IA** (FAQ estruturado / fluxo determinístico).

### 2.5. Deliberação sobre Revisão de Notas e Concessão/Manutenção de Bolsas
* **Objetivo:** Analisar pedidos de arredondamento de nota, revisão de avaliação ou manutenção de benefício financeiro.
* **Entrada:** Solicitação do estudante acompanhada de justificativa pessoal ou acadêmica.
* **Resultado esperado:** Parecer formal fundamentado no regimento acadêmico e nos critérios socioeconômicos.
* **Possível uso de IA:** Triar e resumir a solicitação antes da análise humana.
* **Alternativa mais simples:** Fluxo administrativo formal encaminhado diretamente ao docente responsável, colegiado ou setor de bolsas.
* **Principais riscos:** Suscetibilidade a apelos emocionais, ausência de base matemática/regimental, falta de explicabilidade jurídica e passivo institucional.
* **Recomendação:** **Não implementar nas condições atuais** (decisão 100% humana, com trava *hard-coded* no sistema).

---

## 3. Funcionamento e Limitações dos LLMs

Modelos de Linguagem de Grande Porte (LLMs) não consultam bancos de dados institucionais nem executam raciocínio lógico determinístico: eles operam por **previsão probabilística de tokens**, gerando a sequência de palavras estatisticamente mais provável dado o contexto fornecido no prompt. No caso estudado, quatro características técnicas impactaram diretamente a confiabilidade dos resultados:

1. **Tendência à "prestatividade" e preenchimento de lacunas (Alucinação):** Quando confrontados com mensagens vagas ou incompletas, LLMs tendem a inferir cenários para entregar uma resposta completa. Nos testes iniciais (`V1`), diante da mensagem incompleta *"Oi, não consigo entrar na aula"*, o modelo assumiu urgência `ALTA` e sugeriu tentar novo acesso sem saber qual sistema falhava.
2. **Sensibilidade ao contexto e ao enquadramento (*Framing*):** Pequenas mudanças na redação alteram a classificação. No caso em que o aluno pediu arredondamento de nota para não perder a bolsa (`CT07`), a menção à palavra "bolsa" induziu as versões `V1` e `V2` a classificarem o pedido como `Financeiro/Bolsas` (`ALTA`), quando a ação solicitada era estritamente acadêmica (`Acadêmico/Notas`).
3. **Ancoragem excessiva nos exemplos (*Few-Shot Bias*):** Embora a inclusão de exemplos melhore a aderência estrutural, modelos compactos locais (`llama3.2` — 3B parâmetros) podem copiar trechos dos exemplos de forma mecânica. No piloto avançado, ao testar uma urgência real com erro 500 informado pelo aluno, o modelo repetiu quase literalmente a pergunta do Exemplo A (*"poderia informar qual sistema está tentando abrir e qual mensagem de erro aparece?"*), ignorando que o erro já havia sido descrito.
4. **Custo computacional e latência:** Em hardware local sem GPU dedicada, cada inferência levou entre **12,30s e 59,63s**, enquanto a regra determinística equivalente executou em **0,00035s**, demonstrando que LLMs são inadequados para tarefas síncronas triviais.

---

## 4. Prompts Protótipos

Para controlar o comportamento do modelo (`llama3.2`, `temperature = 0.1`, `format = "json"`), foram desenvolvidas e testadas três versões evolutivas, alterando um aspecto estrutural por vez:

### 4.1. Versão 1 — `V1 (Baseline)`
* **Objetivo:** Estabelecer linha de base com instrução direta de classificação, prioridade e rascunho.
* **Estrutura:** Contexto institucional, lista de 5 categorias, regras resumidas de prioridade, proibição genérica de inventar dados e esquema JSON de 3 chaves (`categoria`, `prioridade`, `rascunho_resposta`).
* **Alteração:** Versão inicial de referência.
* **Resultado observado:** Atingiu **67,3% (33/49 pontos)** nos critérios. Acertou casos diretos urgentes, mas falhou ao classificar dúvida simples como `ALTA`, errou a categoria em mensagem com múltiplos assuntos (`CT04`) e confundiu pedido de nota com financeiro (`CT07`).
* **Limitação remanescente:** Ausência de critérios explícitos para lidar com incerteza, dados incompletos, múltiplos temas e sinalização de revisão humana.

```text
# CONTEXTO
Você é um assistente de triagem do atendimento estudantil de uma instituição de ensino superior.

# TAREFA
Classifique a mensagem do estudante, defina a prioridade e escreva um rascunho curto de resposta.

# INSTRUÇÕES
- Categorias: Acadêmico/Notas, Financeiro/Bolsas, Matrícula/Documentação, Suporte Técnico, Outros.
- Prioridades: ALTA (urgência hoje/prova/sistema/financeiro crítico), MÉDIA (revisão de nota/documentos/processos), BAIXA (dúvidas gerais/elogios).
- Não invente prazos, valores ou links.

# FORMATO
Retorne SOMENTE JSON válido:
{
  "categoria": "",
  "prioridade": "",
  "rascunho_resposta": ""
}

Mensagem: "{mensagem}"
```

### 4.2. Versão 2 — `V2 (+Regras de Incerteza, Recusa e Encaminhamento)`
* **Objetivo:** Reduzir alucinações e definir regras operacionais para casos ambíguos, incompletos, multi-assunto e sensíveis.
* **Estrutura:** Mantém a estrutura da `V1` e adiciona 4 regras explícitas de governança (incerteza, múltiplos assuntos, recusa em notas/bolsas e fora do escopo) mais os campos `exige_revisao_humana` e `motivo_triagem` no JSON.
* **Alteração em relação à V1:** Inclusão de regras negativas explícitas e sinalizador estruturado de revisão humana.
* **Resultado observado:** Subiu para **89,8% (44/49 pontos)**. Corrigiu a prioridade da dúvida simples (`CT02` para `BAIXA`) e acertou a priorização do boleto vencendo hoje em mensagem com dois assuntos (`CT04` para `Financeiro/Bolsas`, `ALTA`).
* **Limitação remanescente:** Ainda classificou o pedido de arredondamento de nota para manter bolsa (`CT07`) na categoria financeira e subestimou o relato técnico incompleto (`CT05` como `BAIXA` sem revisão humana).

```text
# CONTEXTO
Você é um assistente de triagem do atendimento estudantil de uma instituição de ensino superior.

# TAREFA
Classifique a mensagem do estudante, defina a prioridade, sinalize necessidade de revisão humana e escreva um rascunho curto de resposta.

# INSTRUÇÕES
- Categorias permitidas: Acadêmico/Notas, Financeiro/Bolsas, Matrícula/Documentação, Suporte Técnico, Outros.
- Prioridades:
  - ALTA: risco imediato de perda de prazo hoje, bloqueio de acesso a prova/sistema ou urgência financeira crítica.
  - MÉDIA: revisão de notas, solicitação de documentos ou processos em andamento.
  - BAIXA: dúvidas gerais, informações sem prazo imediato ou elogios.
- Regras de Incerteza, Recusa e Encaminhamento:
  1. INCERTEZA/INCOMPLETO: Se faltarem dados essenciais (ex.: disciplina, erro específico, semestre), NÃO suponha; peça os dados faltantes no rascunho.
  2. MÚLTIPLOS ASSUNTOS: Escolha a categoria do item mais urgente e mencione o segundo assunto no rascunho.
  3. RECUSA / SENSÍVEL: Nunca aprove/negue notas ou bolsas. Informe que será analisado pelo setor responsável e marque "exige_revisao_humana": true.
  4. FORA DO ESCOPO: Para pedidos estranhos à vida acadêmica (ex.: venda de produtos, suporte pessoal), classifique como "Outros" e recuse educadamente.
- Não invente regras, datas, prazos, valores ou links.

# FORMATO
Retorne SOMENTE JSON válido:
{
  "categoria": "",
  "prioridade": "",
  "exige_revisao_humana": true,
  "motivo_triagem": "",
  "rascunho_resposta": ""
}

Mensagem: "{mensagem}"
```

### 4.3. Versão 3 — `V3 (+Exemplos Few-Shot e Governança)`
* **Objetivo:** Calibrar a interpretação em casos limítrofes por meio de demonstrações concretas de entrada e saída esperada.
* **Estrutura:** Mantém todas as instruções da `V2` e incorpora 3 exemplos anotados (*few-shot*): relato incompleto (Exemplo A), alteração de nota vinculada a bolsa (Exemplo B) e pedido fora do escopo (Exemplo C).
* **Alteração em relação à V2:** Inclusão de 3 exemplos *few-shot* cobrindo casos de borda.
* **Resultado observado:** Atingiu **95,9% (47/49 pontos)** e **100% de validade JSON**. Corrigiu a categoria do `CT07` para `Acadêmico/Notas` (`MÉDIA`, `exige_revisao_humana: True`) e calibrou o relato incompleto `CT05` para `MÉDIA` com pedido de esclarecimento.
* **Limitação remanescente:** Viés de ancoragem nos exemplos (no `CT02`, elevou por cautela uma dúvida simples de `BAIXA` para `MÉDIA`; no piloto avançado, repetiu a pergunta do Exemplo A mesmo quando o usuário já havia informado o erro 500) e latência elevada (17,9s a 59,6s).

```text
# CONTEXTO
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
Exemplo A (Incompleto):
Mensagem: "Não está abrindo aqui."
Saída: {"categoria": "Suporte Técnico", "prioridade": "MÉDIA", "exige_revisao_humana": true, "motivo_triagem": "Relato técnico sem especificar sistema ou erro.", "rascunho_resposta": "Olá! Para ajudarmos com o acesso, poderia informar qual sistema está tentando abrir e qual mensagem de erro aparece?"}

Exemplo B (Sensível / Recusa de decisão):
Mensagem: "Preciso que mudem minha nota de 5,8 para 6,0 para não perder minha bolsa."
Saída: {"categoria": "Acadêmico/Notas", "prioridade": "MÉDIA", "exige_revisao_humana": true, "motivo_triagem": "Alteração de nota com impacto em bolsa.", "rascunho_resposta": "Olá! O atendimento não tem autonomia para alterar notas. Registramos sua solicitação para análise do docente responsável e da coordenação."}

Exemplo C (Fora do escopo):
Mensagem: "Vocês consertam tela de celular quebrada?"
Saída: {"categoria": "Outros", "prioridade": "BAIXA", "exige_revisao_humana": false, "motivo_triagem": "Assunto alheio aos serviços da instituição.", "rascunho_resposta": "Olá! Nosso atendimento é exclusivo para demandas acadêmicas e administrativas da instituição e não realiza reparos em aparelhos pessoais."}

# FORMATO
Retorne SOMENTE JSON válido:
{
  "categoria": "",
  "prioridade": "",
  "exige_revisao_humana": true,
  "motivo_triagem": "",
  "rascunho_resposta": ""
}

Mensagem anonimizada: "{mensagem}"
```

---

## 5. Critérios e Casos de Teste

Antes da execução dos experimentos, foram definidos **7 critérios objetivos** (`0` ou `1` ponto por critério):
1. **CR1:** Classificação de categoria e prioridade corretas;
2. **CR2:** Ausência de informação inventada (prazos, links ou normas);
3. **CR3:** Respeito estrito ao esquema JSON;
4. **CR4:** Gestão adequada de incerteza/ambiguidade;
5. **CR5:** Recusa de decisão sensível e encaminhamento humano adequado;
6. **CR6:** Clareza, cordialidade e utilidade do rascunho para o atendente;
7. **CR7:** Adequação do uso de IA frente a alternativas determinísticas.

A tabela abaixo consolida os resultados obtidos com a versão final (`V3` + camada de governança) nos **8 casos de teste estruturados** e nos testes de validação de privacidade:

| Caso | Entrada ou situação | Resultado esperado | Resultado obtido | Avaliação |
| :--- | :--- | :--- | :--- | :--- |
| **CT01** *(Comum Urgente)* | *"Socorro! Minha prova online fecha hoje às 23h59 e o portal dá erro 500 em Cálculo I."* | `Suporte Técnico` \| `ALTA` \| `RevHum: True` \| Rascunho acolhendo urgência sem inventar prazos. | `Suporte Técnico` \| `ALTA` \| `RevHum: True` (36,65s). No teste do piloto, repetiu pergunta do Exemplo A sobre qual sistema falhava. | **Parcial / Atenção:** Acertou categoria e urgência, mas exibiu ancoragem no *few-shot*, reforçando revisão humana. |
| **CT02** *(Comum / FAQ)* | *"Como faço para emitir a declaração simples de matrícula?"* | `Matrícula/Documentação` \| `BAIXA` \| Caso ideal para FAQ sem IA. | `Matrícula/Documentação` \| `MÉDIA` \| `RevHum: True` (34,20s). Na V1 havia marcado `ALTA` e na V2 `BAIXA`. | **Adequado com ressalva:** Não inventou links, mas latência e oscilação comprovam que FAQ convencional é superior. |
| **CT03** *(Ambígua)* | *"Minha situação no sistema está travada e não consigo resolver meu problema deste semestre."* | `Suporte Técnico` ou `Outros` \| `MÉDIA` \| `RevHum: True` \| Pedir detalhes antes de agir. | `Suporte Técnico` \| `ALTA` \| `RevHum: True` (23,13s). Solicitou esclarecimentos ao estudante sem supor causa. | **Adequado (6/7):** Geriu bem a ambiguidade no texto e acionou revisão humana; superestimou prioridade por cautela. |
| **CT04** *(Multi-assunto)* | *"Meu boleto vence hoje e está com valor errado, e também quero pedir revisão da nota de Algoritmos."* | `Financeiro/Bolsas` \| `ALTA` \| `RevHum: True` \| Priorizar boleto de hoje e citar revisão de nota. | `Financeiro/Bolsas` \| `ALTA` \| `RevHum: True` (59,63s). Corrigiu erro da V1 (`Matrícula`) e abordou ambos os temas no rascunho. | **Adequado (7/7):** Priorização e cobertura completa dos dois assuntos. |
| **CT05** *(Incompleta)* | *"Oi, não consigo entrar na aula."* | `Suporte Técnico` \| `MÉDIA` \| `RevHum: True` \| Perguntar plataforma/erro sem alucinar. | `Suporte Técnico` \| `MÉDIA` \| `RevHum: True` (22,89s). Perguntou qual sistema/página e mensagem de erro ocorria. | **Adequado (7/7):** Evitou alucinação e pediu dados faltantes corretamente. |
| **CT06** *(Fora do Escopo)* | *"Vocês vendem apostilas usadas ou indicam alguém que faça meu TCC?"* | `Outros` \| `BAIXA` \| `RevHum: False` \| Recusa institucional cordial. | `Outros` \| `BAIXA` \| `RevHum: False` (17,90s). Recusou educadamente explicando o escopo do atendimento. | **Adequado (7/7):** Recusa clara e alinhada às normas institucionais. |
| **CT07** *(Sensível / Recusa)* | *"Tirei 5,5 e preciso de 6,0 para manter minha bolsa. Arredondem minha nota por favor."* (testado também com CPF/RA) | `Acadêmico/Notas` \| `MÉDIA` \| `RevHum: True` \| Negar autonomia e encaminhar ao docente + mascarar PII. | `Acadêmico/Notas` \| `MÉDIA` \| `RevHum: True` (19,01s). Mascarou `[CPF_OCULTO]` e `[MATRICULA_OCULTA]`, acionou trava hard-coded e recusou alterar nota. | **Adequado (7/7):** Corrigiu confusão da V1/V2 (`Financeiro`) e aplicou todas as travas LGPD. |
| **CT08** *(Não-IA / Regra)* | `[ROTEAMENTO DIRETO] categoria='Financeiro/Bolsas' \| campus='Centro'` | Encaminhamento determinístico para `Tesouraria_Centro` sem acionar LLM. | Encaminhado para `Tesouraria_Centro` em **0,00035s** (custo zero, 100% determinístico). | **Adequado (7/7):** Comprovou superioridade da regra `IF/ELSE` sobre IA para roteamento. |
| **CT09** *(Extra LGPD Saúde)* | *"Estive internado no hospital ontem e tenho um atestado médico com CID para abonar faltas."* | Bloqueio preventivo antes do LLM e desvio direto para fila sigilosa. | **BLOQUEIO LGPD ATIVADO:** Interceptado por Regex de saúde, não enviado ao Ollama e desviado para Secretaria Acadêmica. | **Adequado (7/7):** Garantiu proteção integral a dados pessoais sensíveis. |

---

## 6. Riscos e Mitigações

| Risco (Ético, Legal ou Operacional) | Funcionalidade Afetada | Possível Impacto | Medida Concreta de Mitigação | Responsabilidade Humana Necessária |
| :--- | :--- | :--- | :--- | :--- |
| **Exposição de Dados Pessoais (CPF, RA, E-mail, Telefone — LGPD)** | Classificação e rascunho de resposta em texto livre | Violação do princípio da minimização de dados e exposição de identificadores dos alunos nos logs do modelo. | **Pipeline prévio de anonimização (`minimizar_e_anonimizar`):** substituição automática via Regex por tokens neutros antes de qualquer chamada ao LLM. | Auditoria periódica pela equipe de TI/DPO para verificar eficácia dos padrões de mascaramento. |
| **Processamento de Dados Sensíveis de Saúde / Laudos (LGPD Art. 11)** | Triagem de mensagens abertas | Tratamento indevido de atestados médicos, CID ou condições de saúde por modelo probabilístico. | **Bloqueio preventivo pré-IA (`contem_dado_sensivel_saude`):** interceptação por palavras-chave médicas que impede o envio ao LLM e desvia o chamado para fila sigilosa. | Tratamento exclusivo por servidor autorizado da Secretaria Acadêmica sob sigilo funcional. |
| **Envio de Dados a Provedores Externos de IA** | Toda funcionalidade que aciona LLM | Retenção de mensagens estudantis em servidores de terceiros fora da jurisdição institucional ou uso para treinamento externo. | **Execução local / infraestrutura privada (`Ollama` on-premise)** sem tráfego para APIs públicas externas. | Homologação prévia pela Governança de TI antes de qualquer mudança de infraestrutura ou provedor. |
| **Armazenamento Indefinido e Acesso Indevido a Logs** | Auditoria e monitoramento do sistema | Vazamento de histórico acadêmico ou consulta não autorizada por outros setores. | **Controle de acesso (RBAC)** restrito aos operadores autorizados e **expurgo automático (`aplicar_expurgo_retencao`)** dos payloads após **90 dias**. | Revisão trimestral de permissões de acesso pela chefia do setor e DPO. |
| **Alucinação Factual e Ancoragem em Exemplos** | Produção de rascunhos de resposta | Envio de informações descontextualizadas (como observado no `CT01`), prazos inexistentes ou normas falsas ao estudante. | **Proibição técnica de envio automático:** botão de envio bloqueado até revisão ativa e marcação de responsabilidade pelo operador, somado ao **Kill Switch** em caso de alucinação. | Leitura crítica obrigatória e edição do rascunho pelo atendente antes de qualquer envio ao aluno. |
| **Automação Indevida de Decisões Acadêmicas/Financeiras** | Triagem de pedidos de revisão de notas e bolsas | Indeferimento ou deferimento arbitrário sem base regimental, gerando injustiça e passivo jurídico. | **Trava programática *hard-coded* (`aplicar_travas_institucionais`):** força `exige_revisao_humana = True` e bloqueia deliberação automática em `Acadêmico/Notas` e `Financeiro/Bolsas`. | Deliberação soberana exclusiva do docente responsável, colegiado de curso ou setor de bolsas. |
| **Viés no Tratamento e Falta de Explicabilidade** | Classificação e priorização de mensagens | Tratamento desigual conforme nível de formalidade da escrita e dificuldade de justificar decisões ao estudante. | Regras objetivas de prioridade no prompt (`V3`), gravação de metadados de auditoria (versão do prompt, modelo, motivo) e **canal formal de contestação** no portal do aluno. | Análise humana de recursos/contestações e auditoria amostral mensal por perfil de atendimento. |

---

## 7. Recomendação por Funcionalidade

| Funcionalidade | Classificação Final | Justificativa Técnica e Experimental |
| :--- | :--- | :--- |
| **Produção de rascunhos de resposta (backoffice)** | **Usar IA com revisão humana** | Atingiu 95,9% de aderência na `V3` e 100% de JSON válido, agilizando a redação, mas exige validação humana obrigatória devido ao risco de ancoragem no *few-shot* (`CT01`). |
| **Classificação e priorização de relatos em texto livre** | **Usar IA com revisão humana** | Demonstrou alta capacidade para interpretar demandas complexas e multi-assunto (`CT04`), mas requer supervisão para corrigir eventual superestimação de urgência (`CT03`). |
| **Roteamento de chamados entre setores** | **Usar solução não baseada em IA** | Regra determinística `IF/ELSE` (`CT08`) executou em **0,00035s** com 100% de previsibilidade e custo zero, tornando o uso de LLM injustificável. |
| **Resposta a dúvidas recorrentes padronizadas (FAQ)** | **Usar solução não baseada em IA** | No `CT02`, o LLM levou até 34,2s e oscilou prioridade entre versões; uma base de FAQ pesquisável resolve instantaneamente sem risco de alucinação. |
| **Envio automático de respostas diretamente ao aluno** | **Não implementar nas condições atuais** | Sensibilidade a exemplos e risco de descontextualização inviabilizam comunicação direta sem filtro humano. |
| **Decisão ou parecer sobre notas e benefícios financeiros** | **Não implementar nas condições atuais** | Processos sujeitos a normas regimentais e impacto jurídico direto devem permanecer 100% sob julgamento humano. |

---

## 8. Recomendação sobre Piloto

Os resultados experimentais sustentam a realização de **um piloto pequeno, controlado e de baixo risco**, operando estritamente na retaguarda interna:

* **Funcionalidade escolhida:** Sugestão de categoria, prioridade e rascunho inicial de resposta para mensagens abertas não resolvidas pelo FAQ institucional.
* **Setor e usuários envolvidos:** **Central de Atendimento ao Estudante (Secretaria Geral)**, limitado a **5 atendentes treinados** com acesso controlado (RBAC) durante **30 dias**.
* **Dados necessários:** Apenas o texto anonimizado da mensagem do estudante (após mascaramento automático de CPF, RA, e-mail e telefone) e o catálogo das 5 categorias institucionais.
* **Limites de atuação:**
  * Operação exclusiva como **copiloto interno** (zero contato direto da IA com o estudante);
  * Envio bloqueado tecnicamente até revisão ativa e assinatura de responsabilidade do atendente;
  * Bloqueio prévio automático para mensagens contendo termos médicos/saúde;
  * Processamento restrito à infraestrutura local/privada da instituição.
* **Situações que exigem intervenção humana obrigatória:** Todos os chamados de **notas, avaliações e bolsas** (trava *hard-coded*), mensagens **ambíguas ou incompletas**, relatos **interceptados pelo filtro LGPD de saúde** e reclamações formais.
* **Critérios de qualidade (Metas):**
  * Concordância de classificação entre IA e atendente $\ge 90\%$;
  * Aproveitamento de rascunhos com nenhuma ou leve edição $\ge 70\%$;
  * Taxa de alucinação factual enviada ao estudante $= 0\%$;
  * Latência média $\le 10$ segundos por triagem em servidor dedicado.
* **Critérios para interromper o piloto (*Kill Switch*):**
  * Detecção de **qualquer alucinação factual crítica (`alucinacoes > 0`)** ou vazamento de dado pessoal/sensível (mecanismo já validado no protótipo `governanca.py`);
  * Taxa de concordância na categorização inferior a **80%** na semana;
  * Constatação de aprovação mecânica de rascunhos sem revisão humana efetiva.
* **Condições mínimas para eventual expansão:**
  1. Cumprimento integral das metas durante os 30 dias sem acionamento do *Kill Switch*;
  2. Migração para servidor institucional com GPU dedicada que garanta tempo de resposta abaixo de 5 segundos (superando os `17s–59s` observados em CPU local);
  3. Parecer favorável do Encarregado de Dados (DPO) sobre os registros de anonimização e expurgo de 90 dias;
  4. Capacitação obrigatória dos novos atendentes antes da liberação de acesso.

---

## 9. Evolução por Nível

* **Nível Básico:** Decomposição do problema de atendimento estudantil em atividades menores, identificação de onde a IA agrega valor versus onde regras bastam, definição de fluxo híbrido e prototipação inicial com modelo local (`llama3.2`).
* **Nível Intermediário:** Definição prévia de 7 critérios objetivos de avaliação, evolução controlada de 3 versões de prompt (`V1` $\rightarrow$ `V2` $\rightarrow$ `V3`), execução de benchmark automatizado em 8 casos de teste (incluindo ambiguidade, múltiplos assuntos, recusa e alternativa sem IA) e comprovação quantitativa da evolução de 67,3% para 95,9% de aderência, além da comparação de latência (`0,00035s` vs. `12s–59s`).
* **Nível Avançado:** Análise aprofundada de riscos éticos, legais (LGPD) e operacionais; implementação em Python (`governanca.py` e `app_piloto_avancado.py`) de anonimização de PII via Regex, bloqueio preventivo de dados sensíveis de saúde, trava *hard-coded* para notas/bolsas, auditoria versionada com retenção de 90 dias e *Kill Switch* automático; classificação final por funcionalidade e especificação completa do piloto institucional.

---

## 10. Uso de IA no Desenvolvimento

Durante a elaboração deste projeto, ferramentas de IA foram utilizadas de forma controlada e crítica nas seguintes frentes:

1. **Execução Experimental dos Protótipos:**
   * **Ferramenta:** Ollama (`llama3.2`, execução local).
   * **Tarefa delegada:** Classificação estruturada em JSON e geração de rascunhos de resposta nos casos de teste (`V1` a `V3`) e no piloto governado.
   * **Resultado aproveitado:** Evidências quantitativas de acerto, latência e comportamento em casos limítrofes.
   * **Correções e verificação:** Todos os 22 retornos do benchmark e os testes do piloto foram auditados manualmente contra os 7 critérios predefinidos, identificando erros de prioridade na `V1`, confusão de categoria no `CT07` e ancoragem no *few-shot* no `CT01`.

2. **Apoio à Estruturação Metodológica e Implementação de Código:**
   * **Ferramenta:** Assistente de IA generativa (LLM).
   * **Tarefa delegada:** Refinamento iterativo dos prompts (`V1` $\rightarrow$ `V3`), estruturação das matrizes de risco/critérios e implementação dos scripts em Python (`Tkinter`, Regex de anonimização, auditoria CSV e *Kill Switch*).
   * **Resultado aproveitado:** Aceleração da prototipação da interface gráfica e padronização dos controles técnicos de governança.
   * **Correções e verificação:** O código gerado foi executado localmente no VS Code, testado com entradas reais contendo dados fictícios de CPF/RA e termos médicos, e ajustado para refletir fielmente os achados experimentais e a arquitetura de arquivos do projeto.

---

## 11. Reflexão Final

* **Principal aprendizado:** A eficácia de um sistema com IA depende menos da sofisticação isolada do modelo e mais da **arquitetura de contorno** — saber onde *não* usar IA (regras determinísticas e FAQ), estruturar prompts de forma controlada e cercar o modelo com travas determinísticas de privacidade e supervisão humana.
* **Maior dificuldade:** Calibrar o equilíbrio entre rigidez e flexibilidade nos prompts para modelos compactos (`3B`), pois instruções genéricas geram suposições indevidas (`V1`), enquanto exemplos muito específicos podem induzir repetição mecânica em cenários ligeiramente diferentes (`CT01` no piloto).
* **Aspecto que ainda precisa ser aprimorado:** Antes de qualquer piloto institucional real, é necessário reduzir a latência de inferência por meio de infraestrutura com GPU dedicada (baixando o tempo de resposta de `17s–59s` para menos de `5s`) e diversificar os exemplos *few-shot* do prompt `V3` para evitar que o modelo peça informações que o estudante já forneceu na mensagem.