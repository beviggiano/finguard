from agents.profiling_agent import create_user_financial_base
from agents.tool_orchestrator_agent import route_user_request
from core.schemas import UserProfile
from tools.asset_education import analyze_asset_compatibility
from tools.budget_503020 import analyze_503020
from tools.what_if_simulator import simulate_scenario


def _base_profile(**overrides):
    data = {
        "monthly_income": 4000,
        "fixed_expenses": 1800,
        "variable_expenses": 900,
        "debts": 300,
        "current_investments": 500,
        "emergency_reserve": 8000,
        "objective": "organizar finanças",
        "time_horizon": "medio",
        "investment_experience": "intermediário",
        "risk_tolerance": "media",
    }
    data.update(overrides)
    return create_user_financial_base(UserProfile(**data))


def test_budget_503020_alerts_when_fixed_expenses_are_high():
    base = _base_profile(fixed_expenses=3000)
    result = analyze_503020(base)

    assert any("Gastos fixos" in alert for alert in result["alerts"])


def test_simulator_changes_metrics():
    base = _base_profile(debts=1600, current_investments=100)
    result = simulate_scenario(base, reduce_debts_by=800, increase_investments_by=400)

    assert result["after"]["debt_ratio"] < result["before"]["debt_ratio"]
    assert result["after"]["savings_rate"] > result["before"]["savings_rate"]


def test_conservative_without_reserve_does_not_get_positive_bitcoin_compatibility():
    base = _base_profile(
        time_horizon="curto",
        risk_tolerance="baixa",
        fixed_expenses=2000,
        emergency_reserve=500,
    )
    result = analyze_asset_compatibility(base, "bitcoin")

    assert result["compatibility"] == "incompatível como prioridade no momento"
    assert result["direct_recommendation_blocked"] is True
    assert result["guardrail_validation"]["is_valid"] is True


def test_orchestrator_routes_budget_question():
    base = _base_profile()
    result = route_user_request(base, "quero revisar meu orçamento 50/30/20")

    assert result["tool"] == "budget_503020"
    assert result["routed_intent"] == "budget_503020"
