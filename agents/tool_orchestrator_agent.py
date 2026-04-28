"""Agent 2: rule-based financial tool orchestrator."""

import re
import unicodedata

from core.guardrails import get_standard_disclaimer
from core.schemas import UserFinancialBase
from tools.action_plan import generate_action_plan
from tools.asset_education import analyze_asset_compatibility
from tools.budget_503020 import analyze_503020
from tools.financial_score import explain_financial_score
from tools.what_if_simulator import simulate_scenario


def _normalize_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    without_accents = "".join(char for char in normalized if not unicodedata.combining(char))
    return without_accents.lower()


def _contains_any(text: str, terms: tuple[str, ...]) -> bool:
    return any(term in text for term in terms)


def _extract_first_amount(text: str) -> float:
    match = re.search(r"(\d+(?:[.,]\d+)?)", text)
    if not match:
        return 0.0
    return float(match.group(1).replace(",", "."))


def _route_simulation(user_financial_base: UserFinancialBase, normalized_message: str) -> dict:
    amount = _extract_first_amount(normalized_message)
    reduce_variable = 0.0
    increase_investments = 0.0
    reduce_debts = 0.0

    if _contains_any(normalized_message, ("quitar", "divida", "debito")):
        reduce_debts = amount
    elif _contains_any(normalized_message, ("aporte", "invest", "poupar", "guardar")):
        increase_investments = amount
    elif _contains_any(normalized_message, ("reduzir", "cortar", "diminuir")):
        reduce_variable = amount

    return simulate_scenario(
        user_financial_base,
        reduce_variable_expenses_by=reduce_variable,
        increase_investments_by=increase_investments,
        reduce_debts_by=reduce_debts,
    )


def _extract_asset(normalized_message: str) -> str:
    if "btc" in normalized_message or "bitcoin" in normalized_message:
        return "bitcoin"
    if "dolar" in normalized_message or "usd" in normalized_message:
        return "dolar"
    if "ouro" in normalized_message or "gold" in normalized_message:
        return "ouro"
    return "bitcoin"


def route_user_request(user_financial_base: UserFinancialBase, user_message: str) -> dict:
    """Route a free-form user request to a controlled deterministic tool."""
    normalized_message = _normalize_text(user_message)

    if _contains_any(normalized_message, ("50/30/20", "503020", "orcamento", "gastos", "essenciais", "lazer", "poupanca")):
        response = analyze_503020(user_financial_base)
        response["routed_intent"] = "budget_503020"
        return response

    if _contains_any(normalized_message, ("score", "saude financeira", "nota", "pontuacao")):
        response = explain_financial_score(user_financial_base)
        response["routed_intent"] = "financial_score"
        return response

    if _contains_any(normalized_message, ("e se", "simular", "cenario", "reduzir", "aumentar aporte", "quitar")):
        response = _route_simulation(user_financial_base, normalized_message)
        response["routed_intent"] = "what_if_simulator"
        return response

    if _contains_any(normalized_message, ("plano", "acoes", "acao", "o que fazer", "passos")):
        response = generate_action_plan(user_financial_base)
        response["routed_intent"] = "action_plan"
        return response

    if _contains_any(normalized_message, ("bitcoin", "btc", "dolar", "usd", "ouro", "gold", "ativo", "alocar", "exposicao")):
        response = analyze_asset_compatibility(user_financial_base, _extract_asset(normalized_message))
        response["routed_intent"] = "asset_education"
        return response

    return {
        "tool": "fallback",
        "routed_intent": "unknown",
        "message": "Não identifiquei uma ferramenta específica para essa pergunta.",
        "available_tools": [
            "Análise 50/30/20",
            "Score de saúde financeira",
            "Simulador e se",
            "Plano de ação",
            "Análise educacional de ativos",
        ],
        "dados_considerados": {
            "risk_profile": user_financial_base.financial_diagnosis.risk_profile,
            "priority": user_financial_base.financial_diagnosis.priority,
            "score": user_financial_base.financial_diagnosis.financial_health_score,
        },
        "justificativa": "O MVP usa roteamento por regras para evitar respostas livres fora das ferramentas controladas.",
        "limites_da_analise": "Reformule a pergunta mencionando orçamento, score, simulação, plano de ação ou um ativo do MVP.",
        "disclaimer": get_standard_disclaimer(),
    }
