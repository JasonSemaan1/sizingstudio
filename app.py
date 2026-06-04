"""Streamlit interface for the Sizing Studio MVP."""

from copy import deepcopy
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.data_generator import AUSTRALIAN_STATES, generate_customers
from src.impact import calculate_impact, rule_waterfall
from src.rules_engine import PRODUCT_COLUMNS, apply_rules
from src.scenarios import compare_scenarios
from src.sql_generator import generate_where_clause


PRODUCT_LABELS = {
    "HAS_HOME_LOAN": "Home loan",
    "HAS_TRAN_ACCOUNT": "Transaction account",
    "HAS_CAR_INSURANCE": "Car insurance",
    "HAS_HOME_INSURANCE": "Home insurance",
    "HAS_CREDIT_CARD": "Credit card",
}


@st.cache_data
def load_customers() -> pd.DataFrame:
    """Load the stable fake audience used by the simulator."""
    return generate_customers()


def product_requirement_controls() -> dict[str, bool]:
    """Render product controls and return enabled requirements."""
    requirements: dict[str, bool] = {}
    for column in PRODUCT_COLUMNS:
        selection = st.sidebar.selectbox(
            PRODUCT_LABELS[column],
            ("Any", "Must have", "Must not have"),
        )
        if selection != "Any":
            requirements[column] = selection == "Must have"
    return requirements


def requirement_controls() -> dict[str, object]:
    """Render requirement controls and return configured rules."""
    st.sidebar.header("Eligibility requirements")

    age_range = st.sidebar.slider("Age range", 18, 85, (18, 85))
    min_salary = st.sidebar.number_input(
        "Minimum yearly salary",
        min_value=0,
        max_value=250_000,
        value=0,
        step=5_000,
    )
    allowed_states = st.sidebar.multiselect(
        "Allowed states",
        AUSTRALIAN_STATES,
        default=AUSTRALIAN_STATES,
    )
    exclude_hardship = st.sidebar.checkbox("Exclude customers in hardship", True)
    exclude_defaults = st.sidebar.checkbox("Exclude customers with defaults", True)

    st.sidebar.subheader("Product holdings")
    product_requirements = product_requirement_controls()

    rules: dict[str, object] = {
        "exclude_hardship": exclude_hardship,
        "exclude_defaults": exclude_defaults,
        "product_requirements": product_requirements,
    }
    if age_range[0] > 18:
        rules["min_age"] = age_range[0]
    if age_range[1] < 85:
        rules["max_age"] = age_range[1]
    if min_salary > 0:
        rules["min_salary"] = min_salary
    if tuple(allowed_states) != AUSTRALIAN_STATES:
        rules["allowed_states"] = allowed_states
    return rules


def record_requirement_change(rules: dict[str, object], eligible: int) -> None:
    """Record changed requirements in the current Streamlit session."""
    if "event_log" not in st.session_state:
        st.session_state.event_log = []
    if st.session_state.get("previous_rules") == rules:
        return

    st.session_state.event_log.insert(
        0,
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "eligible_audience": eligible,
            "requirements": generate_where_clause(rules).replace("\n", " "),
        },
    )
    st.session_state.previous_rules = deepcopy(rules)


def scenario_controls(rules: dict[str, object]) -> None:
    """Render sidebar controls for saving and deleting scenarios."""
    if "scenarios" not in st.session_state:
        st.session_state.scenarios = {}

    st.sidebar.divider()
    st.sidebar.header("Scenarios")
    scenario_name = st.sidebar.text_input(
        "Scenario name",
        placeholder="e.g. High income audience",
    ).strip()
    if st.sidebar.button("Save current scenario", width="stretch"):
        if scenario_name:
            action = "Updated" if scenario_name in st.session_state.scenarios else "Saved"
            st.session_state.scenarios[scenario_name] = deepcopy(rules)
            st.sidebar.success(f"{action} scenario: {scenario_name}")
        else:
            st.sidebar.error("Enter a scenario name before saving.")

    if st.session_state.scenarios:
        scenario_to_delete = st.sidebar.selectbox(
            "Delete scenario",
            tuple(st.session_state.scenarios),
        )
        if st.sidebar.button("Delete selected scenario", width="stretch"):
            del st.session_state.scenarios[scenario_to_delete]
            st.rerun()


def dropoff_chart(waterfall: pd.DataFrame) -> go.Figure:
    """Build a waterfall of floating exclusions and the final audience."""
    starting_total = int(waterfall.iloc[0]["remaining"])
    rules = waterfall.iloc[1:]

    labels = ["Starting audience"]
    volumes = [starting_total]
    bases = [0]
    colors = ["#1f77b4"]

    for row in rules.itertuples():
        labels.append(row.rule)
        volumes.append(int(row.removed))
        bases.append(int(row.remaining))
        colors.append("#ef553b")

    labels.append("Final eligible audience")
    volumes.append(int(waterfall.iloc[-1]["remaining"]))
    bases.append(0)
    colors.append("#00cc96")

    figure = go.Figure(
        go.Bar(
            x=labels,
            y=volumes,
            base=bases,
            text=[f"{value:,}" for value in volumes],
            textposition="outside",
            marker_color=colors,
            customdata=bases,
            hovertemplate=(
                "%{x}<br>Column volume: %{y:,}"
                "<br>Starts at: %{customdata:,}<extra></extra>"
            ),
        )
    )
    figure.update_layout(
        xaxis_title=None,
        yaxis_title="Customer volume",
        yaxis_range=[0, max(int(starting_total * 1.1), 1)],
        showlegend=False,
    )
    return figure


st.set_page_config(page_title="Sizing Studio", layout="wide")
st.title("Sizing Studio")
st.caption("Live requirements impact simulator using 50,000 fake customer records")

customers = load_customers()
rules = requirement_controls()
impact = calculate_impact(customers, rules)
eligible_customers = apply_rules(customers, rules)
waterfall = rule_waterfall(customers, rules)
record_requirement_change(rules, int(impact["eligible"]))
scenario_controls(rules)

total_col, eligible_col, ineligible_col, rate_col = st.columns(4)
total_col.metric("Before: total audience", f"{impact['total']:,}")
eligible_col.metric(
    "After: eligible audience",
    f"{impact['eligible']:,}",
    delta=f"{impact['eligible'] - impact['total']:,}",
)
ineligible_col.metric("Ineligible audience", f"{impact['ineligible']:,}")
rate_col.metric("Eligible rate", f"{impact['eligible_percentage']:.2f}%")

waterfall_tab, scenario_tab, sql_tab, audience_tab, event_tab = st.tabs(
    (
        "Rule waterfall",
        "Scenario comparison",
        "Generated SQL",
        "Eligible audience",
        "Event log",
    )
)

with waterfall_tab:
    st.subheader("Audience progression through each rule")
    st.caption(
        "Each rule column is the excluded volume floating between audience "
        "levels. Exclusions plus the final audience equal the starting audience."
    )
    st.plotly_chart(dropoff_chart(waterfall), width="stretch")
    st.dataframe(waterfall, hide_index=True, width="stretch")

with scenario_tab:
    st.subheader("Compare saved scenarios")
    if not st.session_state.scenarios:
        st.info("Save at least one named scenario from the sidebar to compare it.")
    else:
        saved_names = list(st.session_state.scenarios)
        selected_names = st.multiselect(
            "Scenarios to compare",
            saved_names,
            default=saved_names,
        )
        if selected_names:
            baseline_name = st.selectbox("Comparison baseline", selected_names)
            comparison = compare_scenarios(
                customers,
                st.session_state.scenarios,
                selected_names,
                baseline_name,
            )
            st.caption(
                f"Differences are calculated against the '{baseline_name}' scenario."
            )
            st.dataframe(
                comparison,
                hide_index=True,
                width="stretch",
                column_config={
                    "eligible": st.column_config.NumberColumn(format="%d"),
                    "ineligible": st.column_config.NumberColumn(format="%d"),
                    "eligible_percentage": st.column_config.NumberColumn(
                        "Eligible %", format="%.2f%%"
                    ),
                    "eligible_difference": st.column_config.NumberColumn(
                        "Eligible difference", format="%+d"
                    ),
                    "percentage_point_difference": st.column_config.NumberColumn(
                        "Percentage-point difference", format="%+.2f"
                    ),
                },
            )
        else:
            st.info("Select at least one saved scenario to compare.")

with sql_tab:
    st.subheader("Display-only SQL-like WHERE clause")
    st.code(generate_where_clause(rules), language="sql")

with audience_tab:
    st.subheader(f"Eligible customer preview ({len(eligible_customers):,} records)")
    st.dataframe(eligible_customers.head(100), hide_index=True, width="stretch")

with event_tab:
    st.subheader("Requirement change history")
    st.dataframe(st.session_state.event_log, hide_index=True, width="stretch")
