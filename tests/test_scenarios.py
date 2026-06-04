import pandas as pd
import pytest

from src.scenarios import compare_scenarios


def sample_customers():
    return pd.DataFrame(
        {
            "age": [20, 30, 40, 50],
            "Year_Salary_Amount": [40_000, 80_000, 120_000, 160_000],
        }
    )


def test_compare_scenarios_calculates_differences_from_baseline():
    scenarios = {
        "Broad": {"min_age": 20},
        "Focused": {"min_age": 40, "min_salary": 100_000},
    }

    comparison = compare_scenarios(
        sample_customers(),
        scenarios,
        baseline_name="Broad",
    )

    assert comparison[["scenario", "eligible", "eligible_difference"]].to_dict(
        "records"
    ) == [
        {"scenario": "Broad", "eligible": 4, "eligible_difference": 0},
        {"scenario": "Focused", "eligible": 2, "eligible_difference": -2},
    ]
    assert comparison["percentage_point_difference"].tolist() == [0.0, -50.0]


def test_compare_scenarios_supports_selected_names_and_baseline():
    scenarios = {
        "A": {"min_age": 20},
        "B": {"min_age": 30},
        "C": {"min_age": 40},
    }

    comparison = compare_scenarios(
        sample_customers(),
        scenarios,
        scenario_names=["B", "C"],
        baseline_name="C",
    )

    assert comparison["scenario"].tolist() == ["B", "C"]
    assert comparison["eligible_difference"].tolist() == [1, 0]


def test_compare_scenarios_returns_empty_table_when_none_are_selected():
    comparison = compare_scenarios(sample_customers(), {})

    assert comparison.empty


def test_baseline_must_be_selected():
    with pytest.raises(ValueError, match="included"):
        compare_scenarios(
            sample_customers(),
            {"A": {}, "B": {}},
            scenario_names=["A"],
            baseline_name="B",
        )
