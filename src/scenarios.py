"""Build comparisons between named requirement scenarios."""

from collections.abc import Mapping, Sequence

import pandas as pd

from src.impact import calculate_impact
from src.sql_generator import generate_where_clause


def compare_scenarios(
    customers: pd.DataFrame,
    scenarios: Mapping[str, Mapping[str, object]],
    scenario_names: Sequence[str] | None = None,
    baseline_name: str | None = None,
) -> pd.DataFrame:
    """Return audience metrics and differences for selected scenarios."""
    names = list(scenario_names) if scenario_names is not None else list(scenarios)
    if not names:
        return pd.DataFrame(
            columns=[
                "scenario",
                "eligible",
                "ineligible",
                "eligible_percentage",
                "eligible_difference",
                "percentage_point_difference",
                "requirements",
            ]
        )

    baseline = baseline_name or names[0]
    if baseline not in names:
        raise ValueError("baseline_name must be included in scenario_names")

    metrics = {name: calculate_impact(customers, scenarios[name]) for name in names}
    baseline_metrics = metrics[baseline]
    rows = []

    for name in names:
        impact = metrics[name]
        rows.append(
            {
                "scenario": name,
                "eligible": impact["eligible"],
                "ineligible": impact["ineligible"],
                "eligible_percentage": impact["eligible_percentage"],
                "eligible_difference": impact["eligible"]
                - baseline_metrics["eligible"],
                "percentage_point_difference": round(
                    impact["eligible_percentage"]
                    - baseline_metrics["eligible_percentage"],
                    2,
                ),
                "requirements": generate_where_clause(scenarios[name]).replace(
                    "\n", " "
                ),
            }
        )

    return pd.DataFrame(rows)
