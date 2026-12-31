"""Check docs/papers.json, then rebuild papers.csv. Run: python scripts/check.py"""
import collections, csv, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
JOBS = {"guide", "train", "build", "find", "describe", "check", "reason", "being", "tested"}
FIELDS = {"general", "health", "science", "business", "public", "industry", "robots"}
KEYS = ["id", "title", "month", "venue", "job", "field", "summary", "url", "code", "in_review", "source"]

papers = json.loads((ROOT / "docs/papers.json").read_text(encoding="utf-8"))
errors = []
for p in papers:
    name = p.get("id", "(no id)")
    if set(p) != set(KEYS):
        errors.append(f"{name}: Keys should be {', '.join(KEYS)}")
        continue
    if p["job"] not in JOBS: errors.append(f"{name}: Unknown job '{p['job']}'")
    if p["field"] not in FIELDS: errors.append(f"{name}: Unknown field '{p['field']}'")
    if not re.fullmatch(r"\d{4}(-(0[1-9]|1[0-2]))?", p["month"]): errors.append(f"{name}: Month should look like 2026-12")
    if not p["url"].startswith("https://"): errors.append(f"{name}: URL should start with https://")
    if len(p["summary"]) > 180: errors.append(f"{name}: Summary is over 180 characters")
    if not isinstance(p["code"], bool) or not isinstance(p["in_review"], bool): errors.append(f"{name}: code and in_review should be true or false")
for i, n in collections.Counter(p.get("id") for p in papers).items():
    if n > 1: errors.append(f"{i}: Listed {n} times")
if errors:
    sys.exit("\n".join(errors))
with open(ROOT / "papers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, KEYS, lineterminator="\n"); w.writeheader(); w.writerows(papers)
print(f"{len(papers)} papers OK")
for job, n in collections.Counter(p["job"] for p in papers).most_common(): print(f"  {job}: {n}")
