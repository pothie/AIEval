"""Harness v0 (2026-12-23): read cases -> call LLM API -> JSONL log.
TODO Mon: fill in API call after choosing provider/budget.
"""
import json, pathlib
CASES = pathlib.Path(__file__).parent.parent / "data" / "cases.jsonl"
def load_cases():
    return [json.loads(l) for l in CASES.read_text().splitlines() if l.strip()]
if __name__ == "__main__":
    print(f"{len(load_cases())} cases loaded")
