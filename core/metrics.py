"""Deterministic financial metrics for FinGuard."""

from core.constants import (
    MAX_DEBT_RATIO,
    MAX_ESSENTIAL_EXPENSE_RATIO,
    MIN_EMERGENCY_RESERVE_MONTHS,
    MIN_SAVINGS_RATE,
    NO_FIXED_EXPENSE_COVERAGE_MONTHS,
)


def _safe_ratio(numerator: float, denominator: float) -> float:
    if denominator <= 0:
        return 0.0
    return max(numerator, 0.0) / denominator


def calculate_savings_rate(current_investments: float, monthly_income: float) -> float:
    """Return monthly investments divided by monthly income."""
    return _safe_ratio(current_investments, monthly_income)


def calculate_debt_ratio(debts: float, monthly_income: float) -> float:
    """Return monthly debt payments divided by monthly income."""
    return _safe_ratio(debts, monthly_income)


def calculate_essential_expense_ratio(fixed_expenses: float, monthly_income: float) -> float:
    """Return fixed expenses divided by monthly income."""
    return _safe_ratio(fixed_expenses, monthly_income)


def calculate_emergency_reserve_coverage(emergency_reserve: float, fixed_expenses: float) -> float:
    """Return how many months of fixed expenses are covered by the reserve.

    If fixed expenses are zero, there is no fixed-expense denominator. The MVP treats
    any non-negative reserve as safely above the minimum coverage threshold.
    """
    if fixed_expenses <= 0:
        return NO_FIXED_EXPENSE_COVERAGE_MONTHS
    return max(emergency_reserve, 0.0) / fixed_expenses


def calculate_financial_health_score(
    *,
    emergency_reserve_coverage: float,
    savings_rate: float,
    debt_ratio: float,
    essential_expense_ratio: float,
    monthly_income: float,
    fixed_expenses: float,
    variable_expenses: float,
    debts: float,
) -> int:
    """Calculate a simple explainable score from 0 to 100."""
    score = 100

    if emergency_reserve_coverage < MIN_EMERGENCY_RESERVE_MONTHS:
        score -= 25
    if savings_rate < MIN_SAVINGS_RATE:
        score -= 20
    if debt_ratio > MAX_DEBT_RATIO:
        score -= 25
    if essential_expense_ratio > MAX_ESSENTIAL_EXPENSE_RATIO:
        score -= 15
    if fixed_expenses + variable_expenses + debts > monthly_income:
        score -= 20

    return max(0, min(100, int(score)))
