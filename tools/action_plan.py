"""Action plan generation tool."""

from core.constants import (
    MAX_DEBT_RATIO,
    MAX_ESSENTIAL_EXPENSE_RATIO,
    MIN_EMERGENCY_RESERVE_MONTHS,
    MIN_SAVINGS_RATE,
)
from core.schemas import UserFinancialBase


def generate_action_plan(user_financial_base: UserFinancialBase) -> dict:
    profile = user_financial_base.user_profile
    diagnosis = user_financial_base.financial_diagnosis

    immediate: list[str] = []
    next_30_days: list[str] = []
    next_90_days: list[str] = []

    metric_to_improve = "financial_health_score"

    if diagnosis.debt_ratio > MAX_DEBT_RATIO:
        metric_to_improve = "debt_ratio"
        immediate.extend([
            "Listar dívidas por valor, parcela, taxa estimada e vencimento.",
            "Suspender novos parcelamentos até o orçamento voltar a caber na renda.",
        ])
        next_30_days.extend([
            "Negociar dívidas mais caras ou com maior impacto mensal.",
            "Direcionar excedentes de gastos variáveis para redução do endividamento.",
        ])
        next_90_days.append("Reduzir o comprometimento mensal com dívidas para abaixo de 30% da renda.")

    if diagnosis.emergency_reserve_coverage < MIN_EMERGENCY_RESERVE_MONTHS:
        metric_to_improve = "emergency_reserve_coverage"
        immediate.extend([
            "Separar uma conta ou aplicação conservadora apenas para reserva de emergência.",
            "Definir uma meta mensal de reserva no início do mês.",
        ])
        next_30_days.extend([
            "Mapear gastos variáveis e escolher cortes temporários.",
            "Automatizar o valor destinado à reserva logo após receber a renda.",
        ])
        next_90_days.append("Buscar pelo menos 3 meses de gastos fixos em reserva antes de assumir riscos maiores.")

    if diagnosis.savings_rate < MIN_SAVINGS_RATE:
        metric_to_improve = "savings_rate"
        immediate.append("Identificar uma despesa variável que possa ser reduzida já neste mês.")
        next_30_days.append("Elevar a poupança mensal em pequenos passos até alcançar pelo menos 10% da renda.")
        next_90_days.append("Revisar se o aumento de poupança é sustentável sem criar novas dívidas.")

    if diagnosis.essential_expense_ratio > MAX_ESSENTIAL_EXPENSE_RATIO:
        metric_to_improve = "essential_expense_ratio"
        immediate.append("Separar gastos fixos essenciais de contratos que podem ser renegociados.")
        next_30_days.append("Revisar moradia, transporte, telefonia, assinaturas e tarifas recorrentes.")
        next_90_days.append("Reduzir a rigidez do orçamento para que gastos fixos não dominem a renda.")

    if not immediate:
        immediate.append("Manter registro mensal de renda, gastos, dívidas, reserva e investimentos.")
    if not next_30_days:
        next_30_days.append("Revisar metas financeiras e confirmar se os aportes continuam alinhados ao objetivo.")
    if not next_90_days:
        next_90_days.append("Acompanhar evolução do score e ajustar metas conforme mudanças de renda ou despesas.")

    return {
        "tool": "action_plan",
        "priority": diagnosis.priority,
        "metric_to_improve": metric_to_improve,
        "immediate_actions": immediate,
        "actions_30_days": next_30_days,
        "actions_90_days": next_90_days,
        "dados_considerados": {
            "main_problem": diagnosis.main_problem,
            "priority": diagnosis.priority,
            "score": diagnosis.financial_health_score,
            "monthly_income": profile.monthly_income,
        },
        "justificativa": "O plano prioriza o maior ponto de fragilidade detectado no diagnóstico e traduz a prioridade em passos mensais.",
        "limites_da_analise": "O plano é educativo e depende da precisão dos dados informados; despesas detalhadas podem mudar a ordem das ações.",
    }
