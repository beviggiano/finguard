"""50/30/20 budget analysis tool."""

from core.constants import (
    BUDGET_503020_REFERENCE,
    MAX_DEBT_RATIO,
    MIN_EMERGENCY_RESERVE_MONTHS,
)
from core.schemas import UserFinancialBase


def _as_percent(value: float) -> float:
    return round(value * 100, 2)


def analyze_503020(user_financial_base: UserFinancialBase) -> dict:
    profile = user_financial_base.user_profile
    diagnosis = user_financial_base.financial_diagnosis

    essential_ratio = diagnosis.essential_expense_ratio
    lifestyle_ratio = profile.variable_expenses / profile.monthly_income
    investments_ratio = diagnosis.savings_rate
    debt_ratio = diagnosis.debt_ratio
    financial_priority_ratio = investments_ratio + debt_ratio

    alerts: list[str] = []
    recommendations: list[str] = []

    if essential_ratio > BUDGET_503020_REFERENCE["essential"]:
        alerts.append("Gastos fixos acima da referência de 50% da renda.")
        recommendations.append("Revisar despesas recorrentes e separar quais são essenciais de fato.")

    if lifestyle_ratio > BUDGET_503020_REFERENCE["lifestyle"]:
        alerts.append("Gastos variáveis acima da referência de 30% da renda.")
        recommendations.append("Reduzir lazer e consumo variável temporariamente para abrir espaço no orçamento.")

    if debt_ratio > MAX_DEBT_RATIO:
        alerts.append("Dívidas mensais acima de 30% da renda.")
        recommendations.append("Priorizar renegociação e quitação das dívidas mais caras.")

    if diagnosis.emergency_reserve_coverage < MIN_EMERGENCY_RESERVE_MONTHS:
        alerts.append("Reserva de emergência abaixo de 3 meses de gastos fixos.")
        recommendations.append("Direcionar parte do bloco financeiro para formar reserva antes de assumir maior volatilidade.")

    if financial_priority_ratio < BUDGET_503020_REFERENCE["financial_priorities"]:
        alerts.append("Poupança, investimentos e redução de dívidas somam menos de 20% da renda.")
        recommendations.append("Aumentar gradualmente o espaço para reserva, investimentos ou redução de dívidas.")

    if not alerts:
        recommendations.append("Manter acompanhamento mensal e ajustar a referência conforme objetivo, renda e custo de vida.")

    return {
        "tool": "budget_503020",
        "reference": {
            "essential": "50%",
            "lifestyle": "30%",
            "financial_priorities": "20%",
        },
        "current_distribution": {
            "essential_expenses": _as_percent(essential_ratio),
            "variable_expenses": _as_percent(lifestyle_ratio),
            "investments": _as_percent(investments_ratio),
            "debts": _as_percent(debt_ratio),
            "financial_priorities_total": _as_percent(financial_priority_ratio),
        },
        "alerts": alerts,
        "recommendations": recommendations,
        "dados_considerados": {
            "monthly_income": profile.monthly_income,
            "fixed_expenses": profile.fixed_expenses,
            "variable_expenses": profile.variable_expenses,
            "debts": profile.debts,
            "current_investments": profile.current_investments,
            "emergency_reserve_coverage": diagnosis.emergency_reserve_coverage,
        },
        "justificativa": "A regra 50/30/20 foi usada como referência flexível para comparar essenciais, estilo de vida e prioridades financeiras.",
        "limites_da_analise": "A referência não é um ótimo universal; renda, cidade, família, dívidas e objetivo podem exigir outra distribuição.",
    }
