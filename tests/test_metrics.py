from core.metrics import (
    calculate_debt_ratio,
    calculate_emergency_reserve_coverage,
    calculate_essential_expense_ratio,
    calculate_financial_health_score,
    calculate_savings_rate,
)


def test_metrics_with_normal_values():
    assert calculate_savings_rate(500, 5000) == 0.10
    assert calculate_debt_ratio(1000, 5000) == 0.20
    assert calculate_essential_expense_ratio(2500, 5000) == 0.50
    assert calculate_emergency_reserve_coverage(7500, 2500) == 3


def test_emergency_reserve_coverage_handles_zero_fixed_expenses():
    coverage = calculate_emergency_reserve_coverage(0, 0)
    assert coverage >= 3


def test_financial_score_is_clamped():
    low_score = calculate_financial_health_score(
        emergency_reserve_coverage=0,
        savings_rate=0,
        debt_ratio=2,
        essential_expense_ratio=2,
        monthly_income=1000,
        fixed_expenses=1500,
        variable_expenses=1000,
        debts=1000,
    )
    high_score = calculate_financial_health_score(
        emergency_reserve_coverage=12,
        savings_rate=0.30,
        debt_ratio=0,
        essential_expense_ratio=0.30,
        monthly_income=1000,
        fixed_expenses=300,
        variable_expenses=200,
        debts=0,
    )

    assert low_score == 0
    assert high_score == 100
