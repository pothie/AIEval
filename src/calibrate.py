import json, pathlib, random
ROOT = pathlib.Path(__file__).parent.parent
cases = {c["id"]: c for c in map(json.loads, (ROOT/"data/cases.jsonl").read_text().splitlines())}
latest = sorted((ROOT/"results").glob("run-*.jsonl"))[-1]
rows = [json.loads(l) for l in latest.read_text().splitlines()]
random.seed(42); sample = random.sample(rows, 20)
with open(ROOT/"results/calibration.md", "w") as f:
    for r in sample:
        c = cases[r["id"]]
        f.write(f"## {r['id']} ({c['category']})\n**Req:** {c['requirement']}\n\n")
        f.write(f"**Expected:** {c['expected_coverage']}\n**Must not:** {c['must_not']}\n\n")
        f.write(r["output"] + "\n\n")
        f.write("**My scores (1-5):** coverage= correctness= priority= expected_results= relevance= executability=\n\n---\n\n")
print("wrote results/calibration.md")