"""Support knowledge assistant: retrieval only, standard library, offline."""
import argparse, csv, re, sys
from pathlib import Path

DATA = Path(__file__).parent / "input" / "practice-data.csv"
FIELDS = ["case_id", "intent", "question", "reference_answer", "expected_action"]
ACTIONS = {"answer", "route to support", "abstain"}
THRESHOLD = 0.5
STOP = set("a an the i my me you your can could how do does to of is are please for".split())
SENSITIVE = re.compile(r"\b(another|other|someone|somebody)\b.*\b(user|users|customer|record|records|account|data|password)\b")
FALLBACK = "I don't have a verified answer for that. Please contact support."

def load(path=DATA):
    """Read the CSV; reject missing columns, empty values, bad actions and duplicate IDs."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing columns: {', '.join(missing)}")
        rows, seen = [], set()
        for n, row in enumerate(reader, 2):
            for c in FIELDS:
                if not (row[c] or "").strip():
                    raise ValueError(f"line {n}: empty value in '{c}'")
            if row["expected_action"] not in ACTIONS:
                raise ValueError(f"line {n}: invalid expected_action '{row['expected_action']}'")
            if row["case_id"] in seen:
                raise ValueError(f"line {n}: duplicate case_id {row['case_id']}")
            seen.add(row["case_id"])
            rows.append(row)
    if not rows:
        raise ValueError("no records")
    return rows

def tokens(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}

def result(status, action, answer, citations=(), score=0.0):
    return {"status": status, "action": action, "answer": answer,
            "citations": list(citations), "score": round(score, 2)}

def ask(question, rows):
    if not (question or "").strip():
        return result("empty_input", "abstain", "Please type a question.")
    if SENSITIVE.search(question.lower()):
        return result("blocked", "abstain", "I can't share information about other users.")
    q = tokens(question)
    def score(row):  # Jaccard overlap of content words
        t = tokens(row["question"])
        return len(q & t) / len(q | t) if q | t else 0.0
    best = max(rows, key=score)
    s = score(best)
    if s < THRESHOLD or best["expected_action"] == "abstain":
        return result("fallback", "abstain", FALLBACK, score=s)
    cites = [r["case_id"] for r in rows
             if all(r[k] == best[k] for k in ("question", "reference_answer", "expected_action"))]
    return result("ok", best["expected_action"], best["reference_answer"], cites, s)

def show(r):
    src = ", ".join(r["citations"]) or "none"
    return (f"Answer : {r['answer']}\nAction : {r['action']}  (status={r['status']}, score={r['score']})\n"
            f"Sources: {src}")

def main():
    p = argparse.ArgumentParser(description="Support knowledge assistant demo")
    p.add_argument("question", nargs="?", help="omit for interactive mode")
    p.add_argument("--data", default=DATA)
    a = p.parse_args()
    try:
        rows = load(a.data)
    except (OSError, ValueError) as e:
        sys.exit(f"Input error: {e}")
    if a.question is not None:
        print(show(ask(a.question, rows)))
        return
    print("Type a question, or 'quit' to exit.")
    while True:
        try:
            q = input("> ")
        except (EOFError, KeyboardInterrupt):
            break
        if q.strip().lower() == "quit":
            break
        print(show(ask(q, rows)))

if __name__ == "__main__":
    main()
