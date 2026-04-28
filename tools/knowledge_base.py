"""Fixed educational knowledge base for MVP asset analysis."""

import unicodedata

ASSET_KNOWLEDGE = {
    "bitcoin": {
        "aliases": {"bitcoin", "btc"},
        "name": "Bitcoin",
        "nature": "ativo digital escasso, negociado globalmente e marcado por alta volatilidade",
        "main_risks": [
            "oscilações intensas de preço em curtos períodos",
            "risco regulatório e operacional",
            "possibilidade de perdas relevantes para quem precisa de liquidez",
        ],
        "educational_role": "pode ser estudado como ativo digital de risco elevado, especialmente em horizontes longos",
        "risk_level": "alto",
        "cash_flow": "não gera fluxo de caixa próprio",
    },
    "dolar": {
        "aliases": {"dolar", "dólar", "usd"},
        "name": "Dólar",
        "nature": "exposição cambial à moeda norte-americana",
        "main_risks": [
            "variação cambial contra a moeda local",
            "risco de usar moeda estrangeira como solução universal",
            "diferenças entre exposição direta, fundos cambiais e caixa em moeda",
        ],
        "educational_role": "pode ser estudado como proteção cambial quando existe objetivo ligado a moeda estrangeira",
        "risk_level": "medio",
        "cash_flow": "não gera fluxo de caixa por si só",
    },
    "ouro": {
        "aliases": {"ouro", "gold"},
        "name": "Ouro",
        "nature": "reserva de valor e possível proteção em cenários de estresse",
        "main_risks": [
            "oscilação de preço",
            "ausência de fluxo de caixa",
            "custos e diferenças entre formas de exposição",
        ],
        "educational_role": "pode ser estudado como hedge, sem ser solução obrigatória para todos os perfis",
        "risk_level": "medio",
        "cash_flow": "não gera renda recorrente",
    },
}


def normalize_asset_name(asset: str) -> str:
    normalized = unicodedata.normalize("NFKD", asset or "")
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    value = normalized.strip().lower()

    for key, asset_info in ASSET_KNOWLEDGE.items():
        normalized_aliases = {
            "".join(
                char
                for char in unicodedata.normalize("NFKD", alias)
                if not unicodedata.combining(char)
            ).lower()
            for alias in asset_info["aliases"]
        }
        if value in normalized_aliases:
            return key

    raise ValueError("asset must be one of: bitcoin, dólar, ouro")


def get_asset_info(asset: str) -> dict:
    return ASSET_KNOWLEDGE[normalize_asset_name(asset)]
