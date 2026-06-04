"""Calculate audience impact and rule waterfall results."""

from collections.abc import Mapping

import pandas as pd

from src.rules_engine import eligibility_mask, evaluate_rules


def calculate_impact(
    customers: pd.DataFrame,
    rules: Mapping[str, object],
) -> dict[str, int | float]:
    """Return headline audience impact metrics."""
    total = len(customers)
    eligible = int(eligibility_mask(customers, rules).sum())
    return {
        "total": total,
        "eligible": eligible,
        "ineligible": total - eligible,
        "eligible_percentage": round((eligible / total * 100) if total else 0.0, 2),
    }


def rule_waterfall(
    customers: pd.DataFrame,
    rules: Mapping[str, object],
) -> pd.DataFrame:
    """Return audience remaining after each enabled rule."""
    rows = [{"rule": "Starting audience", "remaining": len(customers), "removed": 0}]
    combined_mask = pd.Series(True, index=customers.index, dtype=bool)

    for name, rule_mask in evaluate_rules(customers, rules):
        previous_count = int(combined_mask.sum())
        combined_mask &= rule_mask
        remaining = int(combined_mask.sum())
        rows.append(
            {
                "rule": name,
                "remaining": remaining,
                "removed": previous_count - remaining,
            }
        )

    return pd.DataFrame(rows)
