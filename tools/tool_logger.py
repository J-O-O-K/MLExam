import json
from datetime import datetime
from pathlib import Path
from typing import Any


LOG_PATH = Path(__file__).resolve().parent.parent / "logs" / "tool_calls.jsonl"


def log_tool_call(tool_name: str, tool_input: Any, tool_output: Any) -> None:
    """
    Logs one tool call as a JSON line.
    JSONL means each line is one JSON object.
    """
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    log_entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "tool": tool_name,
        "input": tool_input,
        "output": tool_output,
    }

    with LOG_PATH.open("a", encoding="utf-8") as file:
        file.write(json.dumps(log_entry, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    log_tool_call(
        tool_name="example_tool_call",
        tool_input={"question": "Which products sell best?"},
        tool_output={"answer": "Laptop Pro 14"},
    )

    print(f"Tool call logged to: {LOG_PATH}")