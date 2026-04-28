"""Diagnosis helpers used by the profiling agent and scenario simulator."""

import unicodedata

from core.constants import (
    MAX_DEBT_RATIO,
    MAX_ESSENTIAL_EXPENSE_RATIO,
    MIN_EMERGENCY_RESERVE_MONTHS,
    MIN_SAVINGS_RATE,
)
from core.schemas import FinancialDiagnosis, RiskProfile, UserConstraints, UserProfile


def _normalize_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    without_accents = "".join(char for char in normalized if not unicodedata.combining(char))
    return without_accents.strip().lower()


def _experience_level(investment_experience: str) -> int:
    value = _normalize_text(investment_experience)
    if any(term in value for term in ("avanc", "experiente", "profissional")):
        return 2
    if any(term in value for term in ("intermedi", "medio")):
        return 1
    return 0


def determine_risk_profile(user_profile: UserProfile) -> RiskProfile:
    if user_profile.risk_tolerance == "baixa" or user_profile.time_horizon == "curto":
        return "conservador"

    experience = _experience_level(user_profile.investment_experience)

    if user_profile.risk_tolerance == "alta" and user_profile.time_horizon == "longo":
        return "arrojado" if experience >= 2 else "moderado"

    if user_profile.risk_tolerance in {"media", "alta"} and user_profile.time_horizon in {"medio", "longo"}:
        return "moderado"

    return "conservador"


def identify_main_problem_and_priority(
    *,
    savings_rate: float,
    debt_ratio: float,
    essential_expense_ratio: float,
    emergency_reserve_coverage: float,
    monthly_income: float,
    fixed_expenses: float,
    variable_expenses: float,
    debts: float,
) -> tuple[str, str]:
    if debt_ratio > MAX_DEBT_RATIO:
        return "endividamento elevado", "reduzir endividamento"
    if emergency_reserve_coverage < MIN_EMERGENCY_RESERVE_MONTHS:
        return "reserva de emergência insuficiente", "formar reserva de emergência"
    if savings_rate < MIN_SAVINGS_RATE:
        return "baixa capacidade de poupança", "aumentar capacidade de poupança"
    if essential_expense_ratio > MAX_ESSENTIAL_EXPENSE_RATIO:
        return "gastos fixos elevados", "revisar gastos essenciais"
    if fixed_expenses + variable_expenses + debts > monthly_income:
        return "gastos totais acima da renda", "reequilibrar orçamento mensal"
    return "situação financeira sem alerta crítico", "manter consistência e revisar metas"


def build_constraints(
    user_profile: UserProfile,
    diagnosis: FinancialDiagnosis,
) -> UserConstraints:
    requires_emergency_reserve_first = diagnosis.emergency_reserve_coverage < MIN_EMERGENCY_RESERVE_MONTHS
    can_recommend_high_risk_assets = not (
        diagnosis.risk_profile == "conservador"
        or user_profile.risk_tolerance == "baixa"
        or user_profile.time_horizon == "curto"
        or requires_emergency_reserve_first
    )

    return UserConstraints(
        can_recommend_high_risk_assets=can_recommend_high_risk_assets,
        requires_emergency_reserve_first=requires_emergency_reserve_first,
        max_loss_tolerance=user_profile.risk_tolerance,
        recommendation_type="educational",
    )
