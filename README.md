# Support Knowledge Assistant (Task 04)
All data is **synthetic** practice data.

## Setup
Python 3.8+. No packages, API keys or network needed.

## Run
    python3 assistant.py "How do I reset access?"   # one question
    python3 assistant.py                            # interactive demo
    python3 evaluate.py                             # rebuild everything in output/
On Windows use `python` instead of `python3`.

## Original-to-output workflow
1. `input/` holds the supplied files, unchanged.
2. `assistant.py` validates `input/practice-data.csv`, then matches a question to it.
3. `evaluate.py` runs the tests and writes `output/`.

## Files
- `EVALUATION_REPORT.md`: method, results, limitations
- `output/validation-results.csv`: filled validation template
- `output/replay-results.csv`: all 24 records
- `output/paraphrase-results.csv`: reworded and out-of-scope probes
- `output/test-log.txt`: evidence for T01-T06
- `tests/synthetic-paraphrases.csv`: extra probes, synthetic, written for this project

## Input fields
case_id (text ID), intent, question, reference_answer, expected_action
(`answer`, `route to support`, `abstain`). Text fields have no units.
