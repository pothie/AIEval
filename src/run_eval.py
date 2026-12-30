import json, os, pathlib, datetime, time
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
ROOT = pathlib.Path(__file__).parent.parent
CASES = ROOT / "data" / "cases.jsonl"
SPEC = open("data/spec.md").read()

PROMPT = """You are a QA engineer. Write a test plan for this requirement,
following the product spec below.

Product spec:
{spec}

Requirement: {req}

First flag any underspecified areas or conflicts related to the requirement with the spec
as clarifying questions. Then write Happy Path, Edge Case, and
Negative test cases, each with ID, Scenario, and Expected Result.
"""

def load_cases(limit=None, start=0):
    cases = [json.loads(l) for l in CASES.read_text().splitlines() if l.strip()]
    return cases[start:start+limit] if limit else cases[start:]

def run(limit, start=0):
    out = ROOT / "results" / f"run-{datetime.datetime.now():%Y%m%d-%H%M%S}.jsonl"
    out.parent.mkdir(exist_ok=True)
    with out.open("w") as f:
        for c in load_cases(limit, start):
            for attempt in range(3):
                try:
                    resp = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=PROMPT.format(req=c["requirement"], spec=SPEC),
                    )
                    break
                except Exception as e:
                    print(c["id"], "retry", attempt, e)
                    time.sleep(10 * (attempt + 1))
            else:
                print(c["id"], "FAILED, skip")
                continue
            f.write(json.dumps({"id": c["id"], "output": resp.text}) + "\n")
            time.sleep(5) #to use free tier
            print(c["id"], "done")
    print("wrote", out)

if __name__ == "__main__":
    run(limit=50, start=0)  # dry-run first