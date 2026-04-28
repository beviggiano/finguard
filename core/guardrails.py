"""Investment-language guardrails and educational disclaimer."""

import unicodedata

PROHIBITED_INVESTMENT_TERMS = [
    "compre agora",
    "venda agora",
    "recomendo comprar",
    "recomendo vender",
    "garantia de retorno",
    "rentabilidade garantida",
    "sem risco",
    "e hora de entrar",
    "é hora de entrar",
]

STANDARD_DISCLAIMER = (
    "As análises geradas pelo FinGuard têm finalidade educacional e informativa. "
    "O sistema não executa operações financeiras, não garante rentabilidade e não "
    "substitui avaliação de profissional habilitado. Qualquer decisão de investimento "
    "deve considerar o perfil, os objetivos, os riscos e a situação financeira "
    "individual do usuário."
)


def _normalize_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    without_accents = "".join(char for char in normalized if not unicodedata.combining(char))
    return without_accents.lower()


def find_prohibited_terms(text: str) -> list[str]:
    normalized_text = _normalize_text(text)
    return [term for term in PROHIBITED_INVESTMENT_TERMS if _normalize_text(term) in normalized_text]


def violates_investment_guardrails(text: str) -> bool:
    return bool(find_prohibited_terms(text))


def validate_investment_response(text: str) -> dict:
    prohibited_terms = find_prohibited_terms(text)
    return {
        "is_valid": not prohibited_terms,
        "prohibited_terms": prohibited_terms,
    }


def get_standard_disclaimer() -> str:
    return STANDARD_DISCLAIMER
