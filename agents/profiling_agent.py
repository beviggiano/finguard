"""Agent 1: financial profiling and diagnosis."""

from core.diagnosis import build_constraints, determine_risk_profile, identify_main_problem_and_priority
from core.metrics import (
    calculate_debt_ratio,
    calculate_emergency_reserve_coverage,
    calculate_essential_expense_ratio,
    calculate_financial_health_score,
    calculate_savings_rate,
)
from core.schemas import FinancialDiagnosis, UserFinancialBase, UserProfile


def create_user_financial_base(user_profile: UserProfile) -> UserFinancialBase:
    """Create the structured base consumed by the tool orchestrator agent."""
    savings_rate = calculate_savings_rate(user_profile.current_investments, user_profile.monthly_income)
    debt_ratio = calculate_debt_ratio(user_profile.debts, user_profile.monthly_income)
    essential_expense_ratio = calculate_essential_expense_ratio(
        user_profile.fixed_expenses,
        user_profile.monthly_income,
    )
    emergency_reserve_coverage = calculate_emergency_reserve_coverage(
        user_profile.emergency_reserve,
        user_profile.fixed_expenses,
    )
    financial_health_score = calculate_financial_health_score(
        emergency_reserve_coverage=emergency_reserve_coverage,
        savings_rate=savings_rate,
        debt_ratio=debt_ratio,
        essential_expense_ratio=essential_expense_ratio,
        monthly_income=user_profile.monthly_income,
        fixed_expenses=user_profile.fixed_expenses,
        variable_expenses=user_profile.variable_expenses,
        debts=user_profile.debts,
    )
    risk_profile = determine_risk_profile(user_profile)
    main_problem, priority = identify_main_problem_and_priority(
        savings_rate=savings_rate,
        debt_ratio=debt_ratio,
        essential_expense_ratio=essential_expense_ratio,
        emergency_reserve_coverage=emergency_reserve_coverage,
        monthly_income=user_profile.monthly_income,
        fixed_expenses=user_profile.fixed_expenses,
        variable_expenses=user_profile.variable_expenses,
        debts=user_profile.debts,
    )

    diagnosis = FinancialDiagnosis(
        risk_profile=risk_profile,
        savings_rate=savings_rate,
        debt_ratio=debt_ratio,
        essential_expense_ratio=essential_expense_ratio,
        emergency_reserve_coverage=emergency_reserve_coverage,
        financial_health_score=financial_health_score,
        main_problem=main_problem,
        priority=priority,
    )
    constraints = build_constraints(user_profile, diagnosis)
    return UserFinancialBase(
        user_profile=user_profile,
        financial_diagnosis=diagnosis,
        constraints=constraints,
    )
