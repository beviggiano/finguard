from core.guardrails import get_standard_disclaimer, validate_investment_response, violates_investment_guardrails


def test_guardrail_identifies_prohibited_terms():
    assert violates_investment_guardrails("Esse texto diz: compre agora e há rentabilidade garantida.")
    validation = validate_investment_response("Produto sem risco.")
    assert validation["is_valid"] is False
    assert "sem risco" in validation["prohibited_terms"]


def test_standard_disclaimer_is_available():
    disclaimer = get_standard_disclaimer()
    assert "finalidade educacional" in disclaimer
    assert "não garante rentabilidade" in disclaimer
