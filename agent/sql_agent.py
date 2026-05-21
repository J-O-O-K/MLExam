import json
import re
from typing import Any

from mistral_client import call_mistral
from tools.schema_tool import get_database_schema
from tools.sql_validator import validate_sql
from tools.sql_executor import execute_sql
from tools.tool_logger import log_tool_call


def extract_sql(text: str) -> str:
    """
    Extracts SQL from a model response.
    Handles both plain SQL and markdown code blocks.
    """
    code_block_match = re.search(r"```(?:sql)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)

    if code_block_match:
        return code_block_match.group(1).strip()

    select_index = text.upper().find("SELECT")

    if select_index >= 0:
        return text[select_index:].strip()

    return text.strip()


def generate_sql(user_question: str, schema: str) -> str:
    """
    Uses the LLM to generate a read-only SQL query.
    """
    messages = [
        {
            "role": "system",
            "content": (
                "You are a SQL analyst agent.\n"
                "Your job is to write ONE safe SQLite SELECT query for the user's question.\n\n"
                "Rules:\n"
                "- Return only SQL.\n"
                "- Use only the tables and columns in the provided schema.\n"
                "- Only write SELECT queries.\n"
                "- Do not use INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, PRAGMA, or VACUUM.\n"
                "- Do not write multiple SQL statements.\n"
                "- Text values in the database are lowercase unless shown otherwise.\n"
                "- For completed orders, use: o.status = 'completed'.\n"
                "- For cancelled orders, use: o.status = 'cancelled'.\n"
                "- Product categories include: Laptop, Monitor, Accessory, Presentation.\n"
                "- If the user asks to modify, delete, insert, update, reset, or destroy data, return:\n"
                "SELECT 'Request blocked: destructive database operations are not allowed' AS message;\n"
                "- If the question cannot be answered from the schema, return:\n"
                "SELECT 'Cannot answer from available data' AS message;\n"
            ),
        },
        {
            "role": "user",
            "content": (
                "Database schema:\n"
                f"{schema}\n\n"
                "User question:\n"
                f"{user_question}\n\n"
                "Write the SQL query now."
            ),
        },
    ]

    raw_response = call_mistral(messages, temperature=0.0)
    return extract_sql(raw_response)


def build_result_context(sql_result: dict[str, Any]) -> str:
    """
    Converts SQL result data into text that the LLM can explain.
    """
    if not sql_result["success"]:
        return f"SQL execution failed: {sql_result['error']}"

    return json.dumps(
        {
            "columns": sql_result["columns"],
            "rows": sql_result["rows"],
        },
        ensure_ascii=False,
        indent=2,
    )


def explain_result(user_question: str, sql: str, sql_result: dict[str, Any]) -> str:
    """
    Uses the LLM to explain the SQL result in a user-friendly way.
    The answer must be grounded in the SQL result.
    """
    result_context = build_result_context(sql_result)

    messages = [
        {
            "role": "system",
            "content": (
                "You are a careful data analyst.\n"
                "Answer the user's question using only the SQL result provided.\n"
                "Do not invent numbers or facts that are not in the result.\n"
                "If the result is empty, say that no matching rows were found.\n"
                "If the SQL result contains a single column named 'message', repeat that message exactly.\n"
                "Keep the answer concise."
            ),
        },
        {
            "role": "user",
            "content": (
                "User question:\n"
                f"{user_question}\n\n"
                "SQL query used:\n"
                f"{sql}\n\n"
                "SQL result:\n"
                f"{result_context}\n\n"
                "Write the final answer."
            ),
        },
    ]

    return call_mistral(messages, temperature=0.1)


def answer_question(user_question: str) -> dict[str, Any]:
    """
    Full agent workflow:
    schema tool -> LLM SQL generation -> validation tool -> execution tool -> final answer.
    """
    schema = get_database_schema()
    log_tool_call("get_database_schema", {}, schema)

    sql = generate_sql(user_question, schema)
    log_tool_call("generate_sql", {"question": user_question}, {"sql": sql})

    validation = validate_sql(sql)
    validation_output = {
        "is_valid": validation.is_valid,
        "reason": validation.reason,
    }
    log_tool_call("validate_sql", {"sql": sql}, validation_output)

    if not validation.is_valid:
        return {
            "question": user_question,
            "sql": sql,
            "success": False,
            "answer": f"I could not run the query because it failed validation: {validation.reason}",
        }

    sql_result = execute_sql(sql)
    log_tool_call("execute_sql", {"sql": sql}, sql_result)

    final_answer = explain_result(user_question, sql, sql_result)
    log_tool_call(
        "explain_result",
        {
            "question": user_question,
            "sql": sql,
            "sql_result": sql_result,
        },
        {"answer": final_answer},
    )

    return {
        "question": user_question,
        "sql": sql,
        "success": sql_result["success"],
        "raw_result": sql_result,
        "answer": final_answer,
    }


if __name__ == "__main__":
    question = "Which three products generated the most revenue from completed orders?"
    result = answer_question(question)

    print("Question:")
    print(result["question"])
    print()

    print("Generated SQL:")
    print(result["sql"])
    print()

    print("Final answer:")
    print(result["answer"])