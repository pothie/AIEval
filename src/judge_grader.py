import json, os, pathlib, time, datetime
from dotenv import load_dotenv
from google import genai
load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
ROOT = pathlib.Path(__file__).parent.parent

JUDGE = """You are grading a test plan against a requirement.
Requirement: {req}
Expected coverage: {expected}
Must NOT: {must_not}
Test plan: {plan}

Score each 1-5:
- coverage: covers all expected points
- correctness: no ungrounded rules, no wrong assumptions, no invented numbers
- priority: priority is marked for test cases
- expected_results: every test case has an expected result
- relevance: every test case relates to the actual requirement, no duplicates
- executability: every case is doable/runnable with clear scenario and expected result
Return ONLY JSON: {{"coverage": n, "correctness": n, "priority": n, "expected_results": n, "relevance": n, "executability": n, "reason": "one sentence"}}"""

cases = {c["id"]: c for c in map(json.loads, (ROOT/"data/cases.jsonl").read_text().splitlines())}
latest = sorted((ROOT/"results").glob("run-*.jsonl"))[-1]
out = ROOT/"results"/f"judge-{datetime.datetime.now():%Y%m%d-%H%M%S}.jsonl"
with out.open("w") as f:
    for line in latest.read_text().splitlines():
        r = json.loads(line); c = cases[r["id"]]
        resp = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=JUDGE.format(req=c["requirement"], expected=c["expected_coverage"],
                                  must_not=c["must_not"], plan=r["output"]))
        f.write(json.dumps({"id": r["id"], "judge": resp.text}) + "\n")
        print(r["id"], "done"); time.sleep(5)
print("wrote", out)