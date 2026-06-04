import pandas as pd

from src.impact import calculate_impact, rule_waterfall


def test_calculate_impact_returns_audience_counts():
    customers = pd.DataFrame({"age": [20, 30, 40, 50]})

    impact = calculate_impact(customers, {"min_age": 30})

    assert impact == {
        "total": 4,
        "eligible": 3,
        "ineligible": 1,
        "eligible_percentage": 75.0,
    }


def test_rule_waterfall_applies_rules_in_order():
    customers = pd.DataFrame(
        {
            "age": [20, 30, 40, 50],
            "Year_Salary_Amount": [100_000, 40_000, 100_000, 100_000],
        }
    )

    waterfall = rule_waterfall(
        customers,
        {"min_age": 30, "min_salary": 80_000},
    )

    assert waterfall.to_dict("records") == [
        {"rule": "Starting audience", "remaining": 4, "removed": 0},
        {"rule": "Minimum age: 30", "remaining": 3, "removed": 1},
        {"rule": "Minimum salary: $80,000", "remaining": 2, "removed": 1},
    ]
