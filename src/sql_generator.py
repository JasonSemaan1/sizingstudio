"""Generate display-only SQL for configured eligibility rules."""

from collections.abc import Mapping

from src.rules_engine import PRODUCT_COLUMNS


def generate_where_clause(rules: Mapping[str, object]) -> str:
    """Return a SQL-like WHERE clause representing enabled rules."""
    conditions: list[str] = []

    if rules.get("min_age") is not None:
        conditions.append(f"age >= {int(rules['min_age'])}")
    if rules.get("max_age") is not None:
        conditions.append(f"age <= {int(rules['max_age'])}")
    if rules.get("min_salary") is not None:
        conditions.append(f"Year_Salary_Amount >= {int(rules['min_salary'])}")

    allowed_states = rules.get("allowed_states")
    if allowed_states is not None:
        quoted_states = ", ".join(f"'{state}'" for state in allowed_states)
        conditions.append(f"state IN ({quoted_states})" if quoted_states else "1 = 0")

    if rules.get("exclude_hardship"):
        conditions.append("Is_Hardship = FALSE")
    if rules.get("exclude_defaults"):
        conditions.append("has_default = FALSE")

    product_requirements = rules.get("product_requirements", {})
    if not isinstance(product_requirements, Mapping):
        raise TypeError("product_requirements must be a mapping")
    for column in PRODUCT_COLUMNS:
        if column in product_requirements:
            value = "TRUE" if product_requirements[column] else "FALSE"
            conditions.append(f"{column} = {value}")

    if not conditions:
        return "WHERE 1 = 1"
    return "WHERE " + "\n  AND ".join(conditions)
