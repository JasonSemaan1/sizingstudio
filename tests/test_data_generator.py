import pandas as pd
import pytest

from src.data_generator import AUSTRALIAN_STATES, generate_customers


EXPECTED_COLUMNS = [
    "customer_id",
    "age",
    "state",
    "annual_income",
    "is_existing_customer",
    "has_default",
    "Is_Hardship",
    "Is_RBS",
    "Is_RM",
    "Year_Salary_Amount",
    "HAS_HOME_LOAN",
    "HAS_TRAN_ACCOUNT",
    "HAS_CAR_INSURANCE",
    "HAS_HOME_INSURANCE",
    "HAS_CREDIT_CARD",
]


def test_generates_50_000_customers_by_default():
    customers = generate_customers()

    assert len(customers) == 50_000
    assert list(customers.columns) == EXPECTED_COLUMNS
    assert customers["customer_id"].is_unique


def test_generated_values_are_within_expected_ranges():
    customers = generate_customers(customer_count=1_000)

    assert customers["age"].between(18, 85).all()
    assert customers["state"].isin(AUSTRALIAN_STATES).all()
    assert customers["annual_income"].between(20_000, 250_000).all()
    assert customers["is_existing_customer"].dtype == bool
    assert customers["has_default"].dtype == bool
    assert customers["Is_Hardship"].dtype == bool
    assert customers["Is_RBS"].dtype == bool
    assert customers["Is_RM"].dtype == bool
    assert customers["Year_Salary_Amount"].between(20_000, 250_000).all()
    assert pd.api.types.is_integer_dtype(customers["Year_Salary_Amount"])
    assert customers["Year_Salary_Amount"].equals(customers["annual_income"])
    assert customers["HAS_HOME_LOAN"].dtype == bool
    assert customers["HAS_TRAN_ACCOUNT"].dtype == bool
    assert customers["HAS_CAR_INSURANCE"].dtype == bool
    assert customers["HAS_HOME_INSURANCE"].dtype == bool
    assert customers["HAS_CREDIT_CARD"].dtype == bool


def test_same_seed_produces_same_customers():
    first = generate_customers(customer_count=100, seed=7)
    second = generate_customers(customer_count=100, seed=7)

    pd.testing.assert_frame_equal(first, second)


def test_different_seeds_produce_different_customers():
    first = generate_customers(customer_count=100, seed=7)
    second = generate_customers(customer_count=100, seed=8)

    assert not first.equals(second)


@pytest.mark.parametrize("customer_count", [-1, -50_000])
def test_rejects_negative_customer_count(customer_count):
    with pytest.raises(ValueError, match="non-negative"):
        generate_customers(customer_count=customer_count)


@pytest.mark.parametrize("customer_count", [1.5, "100", True])
def test_rejects_non_integer_customer_count(customer_count):
    with pytest.raises(TypeError, match="integer"):
        generate_customers(customer_count=customer_count)
