import sqlite3
from pathlib import Path
from typing import Any

from tools.sql_validator import validate_sql


DB_PATH = Path(__file__).resolve().parent.parent / "database" / "sales_agent.db"


def execute_sql(sql: str) -> dict[str, Any]:
    """
    Validates and executes a read-only SQL query.
    Returns columns, rows, and validation/execution status.
    """
    validation = validate_sql(sql)

    if not validation.is_valid:
        return {
            "success": False,
            "error": validation.reason,
            "columns": [],
            "rows": [],
        }

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]

        return {
            "success": True,
            "error": None,
            "columns": columns,
            "rows": rows,
        }

    except sqlite3.Error as error:
        return {
            "success": False,
            "error": str(error),
            "columns": [],
            "rows": [],
        }

    finally:
        connection.close()


if __name__ == "__main__":
    test_queries = [
        """
        SELECT
            p.name,
            SUM(oi.quantity * oi.unit_price) AS revenue
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        JOIN orders o ON o.order_id = oi.order_id
        WHERE o.status = 'completed'
        GROUP BY p.name
        ORDER BY revenue DESC
        LIMIT 3;
        """,
        "DELETE FROM customers;",
    ]

    for query in test_queries:
        result = execute_sql(query)
        print("SQL:", query.strip())
        print("Result:", result)
        print("---")