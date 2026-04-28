"""Financial score explanation tool."""

from core.constants import (
    MAX_DEBT_RATIO,
    MAX_ESSENTIAL_EXPENSE_RATIO,
    MIN_EMERGENCY_RESERVE_MONTHS,
    MIN_SAVINGS_RATE,
)
from core.schemas import UserFinancialBase


def classify_score(score: int) -> str:
    if score <= 39:
        return "crítico"
    if score <= 59:
        return "atenção"
    if score <= 79:
        return "razoável"
    return "saudável"


def explain_financial_score(user_financial_base: UserFinancialBase) -> dict:
    profile = user_financial_base.user_profile
    diagnosis = user_financial_base.financial_diagnosis

    positives: list[str] = []
    weaknesses: list[str] = []
    recommendations: list[str] = []

    if diagnosis.emergency_reserve_coverage >= MIN_EMERGENCY_RESERVE_MONTHS:
        positives.append("Reserva cobre ao menos 3 meses de gastos fixos.")
    else:
        weaknesses.append("Reserva de emergência abaixo de 3 meses de gastos fixos.")
        recommendations.append("Definir uma meta mensal para reforçar a reserva antes de assumir riscos maiores.")

    if diagnosis.savings_rate >= MIN_SAVINGS_RATE:
        positives.append("Taxa de poupança mensal está em pelo menos 10% da renda.")
    else:
        weaknesses.append("Taxa de poupança mensal abaixo de 10% da renda.")
        recommendations.append("Buscar aumento gradual da poupança por revisão de gastos variáveis.")

    if diagnosis.debt_ratio <= MAX_DEBT_RATIO:
        positives.append("Dívidas mensais estão até 30% da renda.")
    else:
        weaknesses.append("Dívidas mensais acima de 30% da renda.")
        recommendations.append("Priorizar renegociação e direcionar excedentes para reduzir dívidas.")

    if diagnosis.essential_expense_ratio <= MAX_ESSENTIAL_EXPENSE_RATIO:
        positives.append("Gastos fixos estão até 60% da renda.")
    else:
        weaknesses.append("Gastos fixos acima de 60% da renda.")
        recommendations.append("Revisar contratos, moradia, assinaturas e despesas recorrentes.")

    if profile.fixed_expenses + profile.variable_expenses + profile.debts <= profile.monthly_income:
        positives.append("Gastos mensais informados não ultrapassam a renda.")
    else:
        weaknesses.append("Gastos mensais informados ultrapassam a renda.")
        recommendations.append("Montar um ajuste emergencial para que gastos caibam na renda mensal.")

    return {
        "tool": "financial_score",
        "score": diagnosis.financial_health_score,
        "classification": classify_score(diagnosis.financial_health_score),
        "positive_factors": positives,
        "weaknesses": weaknesses,
        "recommendations": recommendations,
        "dados_considerados": {
            "savings_rate": diagnosis.savings_rate,
            "debt_ratio": diagnosis.debt_ratio,
            "essential_expense_ratio": diagnosis.essential_expense_ratio,
            "emergency_reserve_coverage": diagnosis.emergency_reserve_coverage,
        },
        "justificativa": "O score parte de 100 pontos e aplica penalidades simples para reserva baixa, pouca poupança, dívidas altas, gastos fixos elevados e gastos acima da renda.",
        "limites_da_analise": "O score é um indicador educacional simplificado, baseado apenas nos dados informados manualmente.",
    }
