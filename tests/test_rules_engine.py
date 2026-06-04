import pandas as pd

from src.rules_engine import apply_rules, eligibility_mask, evaluate_rules


def sample_customers():
    return pd.DataFrame(
        {
            "customer_id": [1, 2, 3, 4],
            "age": [20, 30, 40, 50],
            "state": ["NSW", "VIC", "NSW", "QLD"],
            "Year_Salary_Amount": [40_000, 80_000, 120_000, 160_000],
            "Is_Hardship": [False, True, False, False],
            "has_default": [False, False, True, False],
            "HAS_HOME_LOAN": [False, True, True, False],
            "HAS_TRAN_ACCOUNT": [True, True, False, True],
            "HAS_CAR_INSURANCE": [False, False, True, True],
            "HAS_HOME_INSURANCE": [False, True, True, False],
            "HAS_CREDIT_CARD": [False, True, True, True],
        }
    )


def test_no_rules_returns_every_customer():
    customers = sample_customers()

    result = apply_rules(customers, {})

    assert result["customer_id"].tolist() == [1, 2, 3, 4]


def test_combined_rules_return_only_eligible_customers():
    rules = {
        "min_age": 25,
        "max_age": 45,
        "min_salary": 70_000,
        "allowed_states": ["NSW", "VIC"],
        "exclude_hardship": True,
        "product_requirements": {"HAS_HOME_LOAN": True},
    }

    result = apply_rules(sample_customers(), rules)

    assert result["customer_id"].tolist() == [3]


def test_exclusion_and_product_rules_can_return_zero_customers():
    rules = {
        "exclude_defaults": True,
        "product_requirements": {
            "HAS_HOME_LOAN": True,
            "HAS_TRAN_ACCOUNT": False,
        },
    }

    assert apply_rules(sample_customers(), rules).empty


def test_eligibility_mask_preserves_customer_index():
    customers = sample_customers().set_index("customer_id")

    mask = eligibility_mask(customers, {"min_age": 40})

    assert mask.index.tolist() == [1, 2, 3, 4]
    assert mask.tolist() == [False, False, True, True]


def test_evaluated_rules_use_stable_order():
    rules = {
        "exclude_defaults": True,
        "min_salary": 50_000,
        "min_age": 25,
    }

    names = [name for name, _ in evaluate_rules(sample_customers(), rules)]

    assert names == [
        "Minimum age: 25",
        "Minimum salary: $50,000",
        "Exclude defaults",
    ]
