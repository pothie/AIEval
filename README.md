# Test Plan Eval

Evaluate an LLM generating test plans / qualification checklists from requirements.

## Layout
- `data/cases.jsonl` — dataset: one requirement case per line
- `src/run_eval.py` — harness: read cases, call LLM, log outputs
- `src/graders.py` — rule grader + LLM-as-judge (from 12-28)
- `results/` — run outputs (JSONL with run metadata)

## Case schema
{"id": "case-001", "requirement": "...", "expected_coverage": ["..."], "notes": "..."}

## Success criteria (from 2026-12-18)
Coverage / instruction following / context retention / no conflicts / no factual errors; priority and executability judged by human + LLM-as-judge. Pass rate is a release decision.
