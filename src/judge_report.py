import json, pathlib, re, collections
ROOT = pathlib.Path(__file__).parent.parent
latest = sorted((ROOT/"results").glob("judge-*.jsonl"))[-1]

dims = ["coverage","correctness","priority","expected_results","relevance","executability"]
totals = collections.Counter(); n = 0
print("id        " + " ".join(f"{d[:4]:>5}" for d in dims) + "  avg")
for line in latest.read_text().splitlines():
    r = json.loads(line)
    m = re.search(r"\{.*\}", r["judge"], re.S)
    if not m:
        print(r["id"], "PARSE FAIL"); continue
    s = json.loads(m.group())
    vals = [s.get(d, 0) for d in dims]
    for d, v in zip(dims, vals): totals[d] += v
    n += 1
    print(r["id"], " ".join(f"{v:>5}" for v in vals), f"  {sum(vals)/len(vals):.2f}")
print("\naverage（n=%d）:" % n)
for d in dims:
    print(f"  {d}: {totals[d]/n:.2f}")