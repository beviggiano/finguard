"""Pydantic schemas used as the contract between FinGuard agents."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

RiskProfile = Literal["conservador", "moderado", "arrojado"]
TimeHorizon = Literal["curto", "medio", "longo"]
RiskTolerance = Literal["baixa", "media", "alta"]
RecommendationType = Literal["educational"]

NonNegativeMoney = Annotated[float, Field(ge=0)]
Ratio = Annotated[float, Field(ge=0)]


class StrictBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True, str_strip_whitespace=True)


class UserProfile(StrictBaseModel):
    monthly_income: Annotated[float, Field(gt=0)]
    fixed_expenses: NonNegativeMoney
    variable_expenses: NonNegativeMoney
    debts: NonNegativeMoney
    current_investments: NonNegativeMoney
    emergency_reserve: NonNegativeMoney
    objective: str
    time_horizon: TimeHorizon
    investment_experience: str
    risk_tolerance: RiskTolerance

    @field_validator("objective", "investment_experience")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("field must not be empty")
        return value.strip()

    @field_validator("time_horizon", "risk_tolerance", mode="before")
    @classmethod
    def normalize_literal_text(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip().lower()
        return value


class FinancialDiagnosis(StrictBaseModel):
    risk_profile: RiskProfile
    savings_rate: Ratio
    debt_ratio: Ratio
    essential_expense_ratio: Ratio
    emergency_reserve_coverage: Ratio
    financial_health_score: Annotated[int, Field(ge=0, le=100)]
    main_problem: str
    priority: str

    @field_validator("main_problem", "priority")
    @classmethod
    def validate_diagnosis_text(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("field must not be empty")
        return value.strip()


class UserConstraints(StrictBaseModel):
    can_recommend_high_risk_assets: bool
    requires_emergency_reserve_first: bool
    max_loss_tolerance: RiskTolerance
    recommendation_type: RecommendationType = "educational"


class UserFinancialBase(StrictBaseModel):
    user_profile: UserProfile
    financial_diagnosis: FinancialDiagnosis
    constraints: UserConstraints
