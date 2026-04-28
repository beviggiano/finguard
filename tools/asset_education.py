"""Educational asset compatibility tool."""

from core.guardrails import get_standard_disclaimer, validate_investment_response
from core.schemas import UserFinancialBase
from tools.knowledge_base import get_asset_info, normalize_asset_name


def _compatibility_for_asset(user_financial_base: UserFinancialBase, asset_key: str, risk_level: str) -> tuple[str, list[str]]:
    diagnosis = user_financial_base.financial_diagnosis
    constraints = user_financial_base.constraints
    profile = user_financial_base.user_profile

    reasons: list[str] = []

    if constraints.requires_emergency_reserve_first:
        reasons.append("a reserva de emergência ainda está abaixo do mínimo de 3 meses de gastos fixos")
    if diagnosis.risk_profile == "conservador":
        reasons.append("o perfil financeiro atual foi classificado como conservador")
    if profile.risk_tolerance == "baixa":
        reasons.append("a tolerância a perdas informada é baixa")
    if profile.time_horizon == "curto":
        reasons.append("o horizonte informado é curto")

    if asset_key == "bitcoin" and not constraints.can_recommend_high_risk_assets:
        return "incompatível como prioridade no momento", reasons

    if reasons:
        return "pode ser estudado com cautela, mas não deve ser prioridade no momento", reasons

    if risk_level == "alto":
        return "pode ser estudado com cautela dentro de uma política de risco compatível", [
            "o perfil e o horizonte informados permitem estudar ativos mais voláteis",
        ]

    return "pode ser estudado como exposição complementar, sem caráter obrigatório", [
        "não há bloqueio principal nas restrições do perfil informado",
    ]


def analyze_asset_compatibility(user_financial_base: UserFinancialBase, asset: str) -> dict:
    asset_key = normalize_asset_name(asset)
    asset_info = get_asset_info(asset_key)
    compatibility, reasons = _compatibility_for_asset(
        user_financial_base,
        asset_key,
        asset_info["risk_level"],
    )

    response = {
        "tool": "asset_education",
        "asset": asset_info["name"],
        "nature": asset_info["nature"],
        "main_risks": asset_info["main_risks"],
        "educational_role": asset_info["educational_role"],
        "cash_flow": asset_info["cash_flow"],
        "compatibility": compatibility,
        "compatibility_reasons": reasons,
        "direct_recommendation_blocked": True,
        "dados_considerados": {
            "risk_profile": user_financial_base.financial_diagnosis.risk_profile,
            "risk_tolerance": user_financial_base.user_profile.risk_tolerance,
            "time_horizon": user_financial_base.user_profile.time_horizon,
            "emergency_reserve_coverage": user_financial_base.financial_diagnosis.emergency_reserve_coverage,
            "can_recommend_high_risk_assets": user_financial_base.constraints.can_recommend_high_risk_assets,
        },
        "justificativa": "A análise transforma a dúvida sobre timing em compatibilidade com perfil, objetivo, horizonte e situação financeira atual.",
        "limites_da_analise": "Não há consulta de preço em tempo real, previsão de mercado ou indicação operacional; a análise é educativa.",
        "disclaimer": get_standard_disclaimer(),
    }
    response["guardrail_validation"] = validate_investment_response(str(response))
    return response
