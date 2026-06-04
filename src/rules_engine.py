"""Evaluate customer eligibility rules."""

from collections.abc import Mapping

import pandas as pd


PRODUCT_COLUMNS = (
    "HAS_HOME_LOAN",
    "HAS_TRAN_ACCOUNT",
    "HAS_CAR_INSURANCE",
    "HAS_HOME_INSURANCE",
    "HAS_CREDIT_CARD",
)


def evaluate_rules(
    customers: pd.DataFrame,
    rules: Mapping[str, object],
) -> list[tuple[str, pd.Series]]:
    """Return enabled eligibility rules as ordered, named boolean masks."""
    evaluated_rules: list[tuple[str, pd.Series]] = []

    if rules.get("min_age") is not None:
        value = int(rules["min_age"])
        evaluated_rules.append((f"Minimum age: {value}", customers["age"] >= value))

    if rules.get("max_age") is not None:
        value = int(rules["max_age"])
        evaluated_rules.append((f"Maximum age: {value}", customers["age"] <= value))

    if rules.get("min_salary") is not None:
        value = int(rules["min_salary"])
        evaluated_rules.append(
            (f"Minimum salary: ${value:,}", customers["Year_Salary_Amount"] >= value)
        )

    allowed_states = rules.get("allowed_states")
    if allowed_states is not None:
        states = list(allowed_states)
        evaluated_rules.append(
            (f"Allowed states: {', '.join(states)}", customers["state"].isin(states))
        )

    if rules.get("exclude_hardship"):
        evaluated_rules.append(("Exclude hardship", ~customers["Is_Hardship"]))

    if rules.get("exclude_defaults"):
        evaluated_rules.append(("Exclude defaults", ~customers["has_default"]))

    product_requirements = rules.get("product_requirements", {})
    if not isinstance(product_requirements, Mapping):
        raise TypeError("product_requirements must be a mapping")

    for column in PRODUCT_COLUMNS:
        if column in product_requirements:
            required = bool(product_requirements[column])
            label = "Require" if required else "Exclude"
            product_name = column.removeprefix("HAS_").replace("_", " ").title()
            evaluated_rules.append(
                (f"{label} {product_name}", customers[column] == required)
            )

    return evaluated_rules


def eligibility_mask(
    customers: pd.DataFrame,
    rules: Mapping[str, object],
) -> pd.Series:
    """Return a boolean mask for customers that satisfy every enabled rule."""
    mask = pd.Series(True, index=customers.index, dtype=bool)
    for _, rule_mask in evaluate_rules(customers, rules):
        mask &= rule_mask
    return mask


def apply_rules(
    customers: pd.DataFrame,
    rules: Mapping[str, object],
) -> pd.DataFrame:
    """Return customers that satisfy every enabled rule."""
    return customers.loc[eligibility_mask(customers, rules)].copy()
