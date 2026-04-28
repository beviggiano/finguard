"""Simple deterministic what-if simulator."""

from agents.profiling_agent import create_user_financial_base
from core.schemas import UserFinancialBase, UserProfile


def _non_negative(value: float) -> float:
    return max(float(value or 0), 0.0)


def simulate_scenario(
    user_financial_base: UserFinancialBase,
    reduce_variable_expenses_by: float = 0,
    increase_investments_by: float = 0,
    reduce_debts_by: float = 0,
) -> dict:
    original = user_financial_base.user_profile
    reduce_variable_expenses_by = _non_negative(reduce_variable_expenses_by)
    increase_investments_by = _non_negative(increase_investments_by)
    reduce_debts_by = _non_negative(reduce_debts_by)

    simulated_profile = UserProfile(
        monthly_income=original.monthly_income,
        fixed_expenses=original.fixed_expenses,
        variable_expenses=max(0.0, original.variable_expenses - reduce_variable_expenses_by),
        debts=max(0.0, original.debts - reduce_debts_by),
        current_investments=original.current_investments + increase_investments_by,
        emergency_reserve=original.emergency_reserve,
        objective=original.objective,
        time_horizon=original.time_horizon,
        investment_experience=original.investment_experience,
        risk_tolerance=original.risk_tolerance,
    )
    simulated_base = create_user_financial_base(simulated_profile)

    original_diagnosis = user_financial_base.financial_diagnosis
    simulated_diagnosis = simulated_base.financial_diagnosis

    return {
        "tool": "what_if_simulator",
        "inputs": {
            "reduce_variable_expenses_by": reduce_variable_expenses_by,
            "increase_investments_by": increase_investments_by,
            "reduce_debts_by": reduce_debts_by,
        },
        "before": {
            "savings_rate": original_diagnosis.savings_rate,
            "debt_ratio": original_diagnosis.debt_ratio,
            "emergency_reserve_coverage": original_diagnosis.emergency_reserve_coverage,
            "financial_health_score": original_diagnosis.financial_health_score,
            "priority": original_diagnosis.priority,
        },
        "after": {
            "savings_rate": simulated_diagnosis.savings_rate,
            "debt_ratio": simulated_diagnosis.debt_ratio,
            "emergency_reserve_coverage": simulated_diagnosis.emergency_reserve_coverage,
            "financial_health_score": simulated_diagnosis.financial_health_score,
            "priority": simulated_diagnosis.priority,
        },
        "score_delta": simulated_diagnosis.financial_health_score - original_diagnosis.financial_health_score,
        "potential_monthly_cashflow_gain": reduce_variable_expenses_by + reduce_debts_by,
        "dados_considerados": {
            "monthly_income": original.monthly_income,
            "original_variable_expenses": original.variable_expenses,
            "original_debts": original.debts,
            "original_current_investments": original.current_investments,
        },
        "justificativa": "O cenário altera apenas os valores informados e recalcula as mesmas métricas determinísticas do diagnóstico inicial.",
        "limites_da_analise": "A simulação não prevê comportamento futuro nem rentabilidade; ela apenas mostra o efeito mecânico das mudanças mensais.",
    }
