"""Generate fake customer data for the Sizing Studio simulator."""

import numpy as np
import pandas as pd


DEFAULT_CUSTOMER_COUNT = 50_000
AUSTRALIAN_STATES = ("NSW", "VIC", "QLD", "WA", "SA", "TAS", "ACT", "NT")


def generate_customers(
    customer_count: int = DEFAULT_CUSTOMER_COUNT,
    seed: int | None = 42,
) -> pd.DataFrame:
    """Return a reproducible fake customer dataset."""
    if not isinstance(customer_count, int) or isinstance(customer_count, bool):
        raise TypeError("customer_count must be an integer")
    if customer_count < 0:
        raise ValueError("customer_count must be non-negative")

    rng = np.random.default_rng(seed)
    salary_amounts = rng.integers(20_000, 250_001, size=customer_count)

    return pd.DataFrame(
        {
            "customer_id": np.arange(1, customer_count + 1),
            "age": rng.integers(18, 86, size=customer_count),
            "state": rng.choice(AUSTRALIAN_STATES, size=customer_count),
            "annual_income": salary_amounts,
            "is_existing_customer": rng.random(customer_count) < 0.35,
            "has_default": rng.random(customer_count) < 0.08,
            "Is_Hardship": rng.random(customer_count) < 0.06,
            "Is_RBS": rng.random(customer_count) < 0.30,
            "Is_RM": rng.random(customer_count) < 0.15,
            "Year_Salary_Amount": salary_amounts,
            "HAS_HOME_LOAN": rng.random(customer_count) < 0.32,
            "HAS_TRAN_ACCOUNT": rng.random(customer_count) < 0.78,
            "HAS_CAR_INSURANCE": rng.random(customer_count) < 0.48,
            "HAS_HOME_INSURANCE": rng.random(customer_count) < 0.42,
            "HAS_CREDIT_CARD": rng.random(customer_count) < 0.55,
        }
    )
