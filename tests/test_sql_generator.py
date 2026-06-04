from src.sql_generator import generate_where_clause


def test_no_rules_generates_unfiltered_clause():
    assert generate_where_clause({}) == "WHERE 1 = 1"


def test_no_allowed_states_generates_always_false_condition():
    assert generate_where_clause({"allowed_states": []}) == "WHERE 1 = 0"


def test_generates_sql_for_supported_rules():
    rules = {
        "min_age": 25,
        "max_age": 70,
        "min_salary": 80_000,
        "allowed_states": ["NSW", "VIC"],
        "exclude_hardship": True,
        "exclude_defaults": True,
        "product_requirements": {
            "HAS_HOME_LOAN": True,
            "HAS_CREDIT_CARD": False,
        },
    }

    assert generate_where_clause(rules) == (
        "WHERE age >= 25\n"
        "  AND age <= 70\n"
        "  AND Year_Salary_Amount >= 80000\n"
        "  AND state IN ('NSW', 'VIC')\n"
        "  AND Is_Hardship = FALSE\n"
        "  AND has_default = FALSE\n"
        "  AND HAS_HOME_LOAN = TRUE\n"
        "  AND HAS_CREDIT_CARD = FALSE"
    )
