from agents.profiling_agent import create_user_financial_base
from core.schemas import UserFinancialBase, UserProfile


def test_user_financial_base_is_created_correctly():
    profile = UserProfile(
        monthly_income=3500,
        fixed_expenses=1900,
        variable_expenses=800,
        debts=400,
        current_investments=200,
        emergency_reserve=1000,
        objective="formar reserva de emergência",
        time_horizon="curto",
        investment_experience="iniciante",
        risk_tolerance="baixa",
    )
    base = create_user_financial_base(profile)

    assert isinstance(base, UserFinancialBase)
    assert base.financial_diagnosis.risk_profile == "conservador"
    assert base.financial_diagnosis.main_problem == "reserva de emergência insuficiente"
    assert base.financial_diagnosis.priority == "formar reserva de emergência"
    assert base.constraints.requires_emergency_reserve_first is True
    assert base.constraints.can_recommend_high_risk_assets is False


def test_high_debt_sets_debt_priority():
    profile = UserProfile(
        monthly_income=3000,
        fixed_expenses=1000,
        variable_expenses=500,
        debts=1200,
        current_investments=400,
        emergency_reserve=5000,
        objective="organizar dívidas",
        time_horizon="medio",
        investment_experience="intermediário",
        risk_tolerance="media",
    )
    base = create_user_financial_base(profile)

    assert base.financial_diagnosis.main_problem == "endividamento elevado"
    assert base.financial_diagnosis.priority == "reduzir endividamento"


def test_low_savings_sets_savings_priority_when_reserve_and_debt_are_ok():
    profile = UserProfile(
        monthly_income=5000,
        fixed_expenses=1500,
        variable_expenses=1000,
        debts=500,
        current_investments=100,
        emergency_reserve=6000,
        objective="aumentar patrimônio",
        time_horizon="longo",
        investment_experience="intermediário",
        risk_tolerance="media",
    )
    base = create_user_financial_base(profile)

    assert base.financial_diagnosis.main_problem == "baixa capacidade de poupança"
    assert base.financial_diagnosis.priority == "aumentar capacidade de poupança"
