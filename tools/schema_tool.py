import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "database" / "sales_agent.db"


def get_database_schema() -> str:
    """
    Reads the SQLite database schema and returns it as plain text.
    This is a tool the agent can use before writing SQL.
    """
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name;
        """
    )

    tables = [row[0] for row in cursor.fetchall()]
    schema_lines = []

    for table in tables:
        schema_lines.append(f"Table: {table}")

        cursor.execute(f"PRAGMA table_info({table});")
        columns = cursor.fetchall()

        for column in columns:
            column_name = column[1]
            column_type = column[2]
            is_required = "NOT NULL" if column[3] else "NULL"
            primary_key = "PRIMARY KEY" if column[5] else ""

            schema_lines.append(
                f"  - {column_name}: {column_type} {is_required} {primary_key}".strip()
            )

        schema_lines.append("")

    connection.close()

    return "\n".join(schema_lines)


if __name__ == "__main__":
    print(get_database_schema())