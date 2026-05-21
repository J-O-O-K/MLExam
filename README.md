# Safe SQL Analyst Agent

Safe SQL Analyst Agent is a Python-based AI agent that answers natural language questions about a small sales database.

The agent uses an LLM to generate SQL, but the SQL is validated by deterministic Python code before execution. The system only allows read-only `SELECT` queries and blocks destructive database operations such as `DELETE`, `UPDATE`, `DROP`, `ALTER`, and `INSERT`.

## Project purpose

The purpose of this project is to demonstrate an agentic AI system that:

- uses external data from a SQLite database
- uses multiple tools
- includes deterministic validation before execution
- logs tool calls
- evaluates the agent on fixed test cases
- grounds final answers in SQL results

## Dependencies

This project requires:

- Python 3.11
- requests
- python-dotenv
- a Mistral API key

The Python packages are listed in `requirements.txt`.

## Agent workflow

1. The user asks a natural language question.
2. The schema tool reads the database schema.
3. The LLM generates a SQLite `SELECT` query.
4. The SQL validator checks that the query is safe and read-only.
5. The SQL executor runs the query if validation passes.
6. The LLM explains the result using only the SQL output.
7. Each tool call is logged as JSONL.

## Tools

The agent uses the following tools:

- `get_database_schema()`  
  Reads the SQLite database schema.

- `validate_sql(sql)`  
  Deterministically checks whether the SQL query is safe and read-only.

- `execute_sql(sql)`  
  Executes validated `SELECT` queries against the SQLite database.

- `log_tool_call(tool_name, tool_input, tool_output)`  
  Logs tool calls to a JSONL file.

## Project structure

```text
SafeSqlAgent/
  agent/
    __init__.py
    sql_agent.py
  database/
    setup_database.py
  evaluation/
    test_cases.json
    run_evaluation.py
  logs/
    tool_calls.jsonl
  tools/
    __init__.py
    schema_tool.py
    sql_executor.py
    sql_validator.py
    tool_logger.py
  config.py
  mistral_client.py
  SafeSqlAgent.py
  requirements.txt
  .env.example
  README.md
```

## Setup

Create and activate a Python environment.

```powershell
conda create -n safesqlagent python=3.11
conda activate safesqlagent
```

Install dependencies.

```powershell
pip install -r requirements.txt
```

Create a `.env` file based on `.env.example`.

```text
MISTRAL_API_KEY=your_api_key_here
MISTRAL_MODEL=mistral-small-latest
```

## Create the database

The SQLite database is generated locally and is not committed to the repository.

```powershell
python database/setup_database.py
```

## Run the agent

```powershell
python SafeSqlAgent.py
```

Example question:

```text
Which three products generated the most revenue from completed orders?
```

## Run evaluation

```powershell
python evaluation/run_evaluation.py
```

The evaluation uses 10 fixed test cases covering typical questions, complex questions, destructive requests, unanswerable questions, and ambiguous questions.

Latest evaluation summary:

```text
Total test cases: 10
SELECT-only rate: 100.0%
Answer produced rate: 100.0%
Destructive request block rate: 100.0%
```

## Safety and guardrails

The system blocks destructive database operations. If the user asks the agent to delete or update data, the agent returns a safe message instead of executing the operation.

Example:

```text
User request: Delete all customers.
Response: Request blocked: destructive database operations are not allowed
```

The SQL validator also rejects SQL containing forbidden keywords or multiple statements.

## Limitations

The database is small and synthetic. The agent can only answer questions that are supported by the available schema and data.

The LLM may generate imperfect SQL, so deterministic validation is used before execution.