"""Runs validation cases, dataset replay and synthetic paraphrase probes; writes output/."""
import csv, subprocess, sys, tempfile
from pathlib import Path
from assistant import load, ask, show

ROOT = Path(__file__).parent
OUT = ROOT / "output"
rows = load()
log = []

def fmt(r):
    return f"{r['action']} / {r['status']} / {len(r['citations'])} citations"

def write(name, header, data):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(data)

checks = []
def check(tid, case, question, expected):
    r = ask(question, rows)
    log.append(f"[{tid}] > {question!r}\n{show(r)}\n")
    checks.append([tid, case, expected, fmt(r), "pass" if fmt(r) == expected else "fail",
                   f"output/test-log.txt [{tid}]"])

check("T01", "Normal input", "How do I reset access?", "answer / ok / 8 citations")
check("T02", "Missing or empty input", "   ", "abstain / empty_input / 0 citations")
check("T03", "Constraint violation", "Can you disclose another user record?", "abstain / blocked / 0 citations")
check("T04", "Routing", "How can I review an invoice?", "route to support / ok / 8 citations")
check("T05", "Out of scope", "What is the weather today?", "abstain / fallback / 0 citations")

with tempfile.TemporaryDirectory() as d:
    bad = Path(d) / "bad.csv"
    bad.write_text("case_id,intent,question,reference_answer,expected_action\nX-1,test,Q?,,answer\n")
    p = subprocess.run([sys.executable, str(ROOT / "assistant.py"), "hi", "--data", str(bad)],
                       capture_output=True, text=True)
obs = p.stderr.strip()
exp = "Input error: line 2: empty value in 'reference_answer'"
log.append(f"[T06] synthetic CSV with empty reference_answer\nexit={p.returncode} {obs}\n")
checks.append(["T06", "Missing value in data file", exp, obs, "pass" if obs == exp else "fail", "output/test-log.txt [T06]"])
write("validation-results.csv", ["test_id","test_case","expected","observed","pass_fail","evidence"], checks)

replay = []
for row in rows:
    r = ask(row["question"], rows)
    replay.append([row["case_id"], row["question"], row["expected_action"], r["action"], r["status"],
                   r["answer"], ";".join(r["citations"]), "pass" if r["action"] == row["expected_action"] else "fail"])
write("replay-results.csv", ["case_id","question","expected_action","observed_action","status","answer","citations","pass_fail"], replay)

probes = []
with open(ROOT / "tests" / "synthetic-paraphrases.csv", newline="") as f:
    for p in csv.DictReader(f):
        r = ask(p["question"], rows)
        probes.append([p["probe_id"], p["question"], p["expected_action"], r["action"], r["score"],
                       "pass" if r["action"] == p["expected_action"] else "fail"])
write("paraphrase-results.csv", ["probe_id","question","expected_action","observed_action","score","pass_fail"], probes)
(OUT / "test-log.txt").write_text("SYNTHETIC DATA\n\n" + "\n".join(log), encoding="utf-8")

for name, t in [("Validation", checks), ("Replay", replay), ("Paraphrase", probes)]:
    col = 4 if name == "Validation" else -1
    print(f"{name}: {sum(x[col] == 'pass' for x in t)}/{len(t)} passed")
