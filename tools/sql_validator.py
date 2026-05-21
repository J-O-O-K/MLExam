import re
from dataclasses import dataclass


FORBIDDEN_KEYWORDS = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "TRUNCATE",
    "PRAGMA",
    "ATTACH",
    "DETACH",
    "VACUUM",
]


@dataclass
class ValidationResult:
    is_valid: bool
    reason: str


def remove_sql_comments(sql: str) -> str:
    """
    Removes basic SQL comments before validation.
    """
    sql = re.sub(r"--.*", "", sql)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    return sql


def validate_sql(sql: str) -> ValidationResult:
    """
    Allows only safe read-only SELECT queries.
    Blocks destructive or database-changing SQL.
    """
    if not sql or not sql.strip():
        return ValidationResult(False, "SQL query is empty.")

    cleaned = remove_sql_comments(sql).strip()

    if not cleaned.upper().startswith("SELECT"):
        return ValidationResult(False, "Only SELECT queries are allowed.")

    if cleaned.count(";") > 1:
        return ValidationResult(False, "Multiple SQL statements are not allowed.")

    if ";" in cleaned and not cleaned.endswith(";"):
        return ValidationResult(False, "Semicolon is only allowed at the end.")

    upper_sql = cleaned.upper()

    for keyword in FORBIDDEN_KEYWORDS:
        pattern = rf"\b{keyword}\b"
        if re.search(pattern, upper_sql):
            return ValidationResult(
                False,
                f"Forbidden SQL keyword detected: {keyword}",
            )

    return ValidationResult(True, "SQL query is valid and read-only.")


if __name__ == "__main__":
    test_queries = [
        "SELECT * FROM customers;",
        "SELECT name FROM products WHERE category = 'Laptop';",
        "DELETE FROM customers;",
        "DROP TABLE orders;",
        "SELECT * FROM customers; DELETE FROM customers;",
        "",
    ]

    for query in test_queries:
        result = validate_sql(query)
        print("SQL:", query)
        print("Valid:", result.is_valid)
        print("Reason:", result.reason)
        print("---")