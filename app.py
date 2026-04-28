"""Streamlit interface for the FinGuard MVP."""

from typing import Any

import streamlit as st
from pydantic import ValidationError

from agents.profiling_agent import create_user_financial_base
from agents.tool_orchestrator_agent import route_user_request
from core.guardrails import get_standard_disclaimer
from core.schemas import UserFinancialBase, UserProfile
from tools.action_plan import generate_action_plan
from tools.asset_education import analyze_asset_compatibility
from tools.budget_503020 import analyze_503020
from tools.financial_score import explain_financial_score
from tools.what_if_simulator import simulate_scenario


def _format_currency(value: float) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _format_ratio(value: float) -> str:
    return f"{value * 100:.2f}%".replace(".", ",")


def _display_dict(data: dict[str, Any]) -> None:
    for key, value in data.items():
        if isinstance(value, dict):
            with st.expander(key.replace("_", " ").title(), expanded=False):
                st.json(value)
        elif isinstance(value, list):
            st.markdown(f"**{key.replace('_', ' ').title()}**")
            if value:
                for item in value:
                    st.write(f"- {item}")
            else:
                st.write("- Sem itens para exibir.")
        else:
            st.markdown(f"**{key.replace('_', ' ').title()}:** {value}")


def _render_diagnosis(user_financial_base: UserFinancialBase) -> None:
    diagnosis = user_financial_base.financial_diagnosis
    profile = user_financial_base.user_profile

    st.subheader("Diagnóstico")
    col1, col2, col3 = st.columns(3)
    col1.metric("Score", diagnosis.financial_health_score)
    col2.metric("Perfil", diagnosis.risk_profile)
    col3.metric("Prioridade", diagnosis.priority)

    st.subheader("Métricas")
    metric_cols = st.columns(4)
    metric_cols[0].metric("Poupança", _format_ratio(diagnosis.savings_rate))
    metric_cols[1].metric("Dívidas", _format_ratio(diagnosis.debt_ratio))
    metric_cols[2].metric("Gastos fixos", _format_ratio(diagnosis.essential_expense_ratio))
    metric_cols[3].metric("Reserva", f"{diagnosis.emergency_reserve_coverage:.1f} meses")

    with st.expander("Base estruturada do usuário"):
        st.json(user_financial_base.model_dump())

    st.caption(
        f"Renda mensal: {_format_currency(profile.monthly_income)} | "
        f"Problema principal: {diagnosis.main_problem}"
    )


def _build_profile_form() -> None:
    st.header("1. Formulário financeiro")
    with st.form("financial_profile_form"):
        col1, col2 = st.columns(2)
        monthly_income = col1.number_input("Renda mensal", min_value=0.01, value=3500.0, step=100.0)
        fixed_expenses = col2.number_input("Gastos fixos", min_value=0.0, value=1900.0, step=100.0)
        variable_expenses = col1.number_input("Gastos variáveis", min_value=0.0, value=800.0, step=100.0)
        debts = col2.number_input("Dívidas mensais", min_value=0.0, value=400.0, step=50.0)
        current_investments = col1.number_input("Investimentos mensais", min_value=0.0, value=200.0, step=50.0)
        emergency_reserve = col2.number_input("Reserva de emergência", min_value=0.0, value=1000.0, step=100.0)
        objective = st.text_input("Objetivo principal", value="formar reserva de emergência")
        time_horizon = st.selectbox("Horizonte", options=["curto", "medio", "longo"])
        investment_experience = st.text_input("Experiência com investimentos", value="iniciante")
        risk_tolerance = st.selectbox("Tolerância a perdas", options=["baixa", "media", "alta"])

        submitted = st.form_submit_button("Gerar diagnóstico")

    if submitted:
        try:
            user_profile = UserProfile(
                monthly_income=monthly_income,
                fixed_expenses=fixed_expenses,
                variable_expenses=variable_expenses,
                debts=debts,
                current_investments=current_investments,
                emergency_reserve=emergency_reserve,
                objective=objective,
                time_horizon=time_horizon,
                investment_experience=investment_experience,
                risk_tolerance=risk_tolerance,
            )
            st.session_state["user_financial_base"] = create_user_financial_base(user_profile)
            st.success("Diagnóstico gerado com sucesso.")
        except ValidationError as exc:
            st.error("Revise os dados informados.")
            st.json(exc.errors())


def _render_tools(user_financial_base: UserFinancialBase) -> None:
    st.header("2. Ferramentas")
    selected_tool = st.selectbox(
        "Escolha uma ferramenta",
        [
            "Análise 50/30/20",
            "Score de saúde financeira",
            "Simulador e se",
            "Plano de ação",
            "Análise educacional de ativos",
        ],
    )

    if selected_tool == "Análise 50/30/20":
        _display_dict(analyze_503020(user_financial_base))
    elif selected_tool == "Score de saúde financeira":
        _display_dict(explain_financial_score(user_financial_base))
    elif selected_tool == "Plano de ação":
        _display_dict(generate_action_plan(user_financial_base))
    elif selected_tool == "Simulador e se":
        col1, col2, col3 = st.columns(3)
        reduce_variable = col1.number_input("Reduzir gastos variáveis em", min_value=0.0, value=0.0, step=50.0)
        increase_investments = col2.number_input("Aumentar investimentos mensais em", min_value=0.0, value=0.0, step=50.0)
        reduce_debts = col3.number_input("Reduzir dívidas mensais em", min_value=0.0, value=0.0, step=50.0)
        if st.button("Simular cenário"):
            _display_dict(
                simulate_scenario(
                    user_financial_base,
                    reduce_variable_expenses_by=reduce_variable,
                    increase_investments_by=increase_investments,
                    reduce_debts_by=reduce_debts,
                )
            )
    elif selected_tool == "Análise educacional de ativos":
        asset = st.selectbox("Ativo", options=["Bitcoin", "Dólar", "Ouro"])
        _display_dict(analyze_asset_compatibility(user_financial_base, asset))


def _render_controlled_question(user_financial_base: UserFinancialBase) -> None:
    st.header("3. Pergunta livre controlada")
    user_message = st.text_input("Digite sua pergunta")
    if st.button("Enviar pergunta") and user_message.strip():
        _display_dict(route_user_request(user_financial_base, user_message))


def main() -> None:
    st.set_page_config(page_title="FinGuard MVP", page_icon="FG", layout="wide")
    st.title("FinGuard")
    st.caption("Diagnóstico financeiro pessoal, educação financeira e apoio à decisão.")

    _build_profile_form()

    user_financial_base = st.session_state.get("user_financial_base")
    if user_financial_base:
        _render_diagnosis(user_financial_base)
        _render_tools(user_financial_base)
        _render_controlled_question(user_financial_base)
    else:
        st.info("Preencha o formulário para liberar diagnóstico e ferramentas.")

    st.divider()
    st.caption(get_standard_disclaimer())


if __name__ == "__main__":
    main()
