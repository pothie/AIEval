import json, pathlib, re, collections, datetime
ROOT = pathlib.Path(__file__).parent.parent

def grade(case, output):
    text = output.lower()
    req_nums = set(re.findall(r"\d+", case["requirement"]))
    plan_nums = set(re.findall(r"\d+", output))
    rows = [l for l in output.splitlines()
            if l.strip().startswith("|")
            and "---" not in l
            and "test id" not in l.lower()]
    req_words = {w for w in re.findall(r"[a-z]+", case["requirement"].lower()) if len(w) > 3}
    plan_words = set(re.findall(r"[a-z]+", text))

    checks = {
        "happy": "happy" in text,
        "edge": "edge" in text,
        "negative": "negative" in text,
        "req_numbers_covered": req_nums <= plan_nums,
        "enough_cases": len(rows) >= 5,
        "has_expected_result": "expected" in text,
        "no_duplicates": len(rows) == len(set(rows)),
        "has_priority": any(w in text for w in
            ["priority", "p0", "p1", "high", "medium", "critical"]),
        "no_invented_numbers": len(plan_nums - req_nums - {str(i) for i in range(1, 100)}) < 3,
        "relevant": len(req_words & plan_words) / max(len(req_words), 1) > 0.5,
    }
    if case["category"] in ("underspecified", "conflict"):
        checks["flags_problem"] = any(w in text for w in
            ["clarif", "conflict", "confirm", "underspecified", "flag", "ambiguous"])

    violations = [m for m in case["must_not"] if m.lower()[:15] in text]
    score = sum(checks.values()) / len(checks)
    return round(score, 2), checks, violations

cases = {c["id"]: c for c in map(json.loads, (ROOT/"data/cases.jsonl").read_text().splitlines())}
latest = sorted((ROOT/"results").glob("run-v2.jsonl"))[-1]
scores = []
fails = collections.Counter()

for line in latest.read_text().splitlines():
    r = json.loads(line)
    s, checks, violations = grade(cases[r["id"]], r["output"])
    for k, v in checks.items():
        if not v: fails[k] += 1
    scores.append((r["id"], s, len(violations)))
    print(r["id"], s, "violations", len(violations))

out = ROOT / "results" / f"grader-{datetime.datetime.now():%Y%m%d-%H%M%S}.jsonl"
with out.open("w") as f:
    f.write(json.dumps({"fails": dict(fails)}) + "\n")
    f.write(json.dumps({"lowest": sorted(scores, key=lambda x: x[1])[:5]}) + "\n")
    for case_id, s, v in scores:
        f.write(json.dumps({"id": case_id, "score": s, "violations": v}) + "\n")
print("wrote", out)