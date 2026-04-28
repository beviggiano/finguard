# FinGuard MVP

FinGuard é um MVP de diagnóstico financeiro pessoal, educação financeira e apoio à decisão. Ele coleta dados financeiros informados manualmente, calcula métricas determinísticas, classifica o perfil financeiro, gera um score de saúde financeira e aciona ferramentas educativas.

O sistema não é um robô de investimento, não executa operações financeiras, não promete rentabilidade e não substitui avaliação de profissional habilitado.

## Arquitetura

O MVP segue a arquitetura em dois agentes proposta no documento “FinGuard — Arquitetura de Agentes e Plano de Implementação”.

- Agente 1, em `agents/profiling_agent.py`: recebe um `UserProfile`, calcula métricas em Python e retorna uma `UserFinancialBase` validada por Pydantic.
- Agente 2, em `agents/tool_orchestrator_agent.py`: recebe a `UserFinancialBase` e roteia perguntas para ferramentas controladas por regras simples.

O contrato entre agentes é sempre estruturado:

- `UserProfile`
- `FinancialDiagnosis`
- `UserConstraints`
- `UserFinancialBase`

## Ferramentas do MVP

- Análise 50/30/20 como referência flexível.
- Explicação do score de saúde financeira.
- Simulador determinístico de cenários.
- Plano de ação com ações imediatas, 30 dias e 90 dias.
- Análise educacional de Bitcoin, dólar e ouro.

As análises de ativos são educativas e verificam compatibilidade com perfil, objetivo, horizonte e reserva de emergência. O MVP não usa API externa, RAG ou NotebookLM como dependência central.

## Instalação

Entre na pasta do projeto:

```bash
cd finguard
python -m venv .venv
```

Ative o ambiente no Linux ou macOS:

```bash
source .venv/bin/activate
```

Ative o ambiente no Windows:

```bash
.venv\Scripts\activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Execução

```bash
streamlit run app.py
```

Fluxo esperado:

1. Preencher o formulário financeiro.
2. Gerar diagnóstico validado por Pydantic.
3. Ver score, métricas, perfil e prioridade.
4. Usar ferramentas por seletor.
5. Fazer perguntas livres controladas pelo roteador do Agente 2.

## Testes

```bash
pytest
```

Os testes cobrem métricas, divisão por zero, limites de score, criação da base estruturada, diagnóstico, ferramentas, simulador e guardrails.

## Limites

- Os dados são informados manualmente pelo usuário.
- Não há leitura automática de extrato.
- Não há consulta de preços em tempo real.
- Não há previsão de mercado.
- Não há recomendação direta de compra ou venda de ativos.
- A regra 50/30/20 é uma referência, não uma regra universal.
- O score é uma aproximação educativa baseada nos dados informados.

## Disclaimer

As análises geradas pelo FinGuard têm finalidade educacional e informativa. O sistema não executa operações financeiras, não garante rentabilidade e não substitui avaliação de profissional habilitado. Qualquer decisão de investimento deve considerar o perfil, os objetivos, os riscos e a situação financeira individual do usuário.
