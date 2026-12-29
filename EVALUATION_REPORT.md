# Evaluation Report: Support Knowledge Assistant
Synthetic data. Tools: Python standard library.

## Method
1. A privacy rule blocks requests about other users' data.
2. Common words are removed and the question is compared with each record by word overlap (Jaccard).
3. A score below 0.5, or a match to an `abstain` record, gives the fallback.
4. Answers are the reference answer word for word, citing every matching case_id.

## Results
| Check | Result |
|---|---|
| Validation cases T01-T06 | 6/6 passed |
| Replay of the supplied records | 24/24 passed |
| Synthetic paraphrase and out-of-scope probes | 7/9 passed |

The replay is **not** a measure of accuracy on new questions: it tests the same data the
assistant searches, and the 24 records contain only 3 distinct questions.

## Failures
- P03 "I forgot my password" and P05 "Where is my bill?" should have matched, but share no
  words with the stored questions. The assistant fell back safely instead of answering.

## Limitations
- Word matching only: no synonyms, spelling correction or non-English support.
- Only two answerable topics.
- The privacy rule is a simple pattern and is not a security control. P07 ("John's records")
  was refused by the low-score fallback, not by this rule.
- The 0.5 threshold was chosen for this small dataset and is not tuned on separate data.
- Answers are only as correct as the reference data.

## Assumptions
- No preceding task output was supplied, so a small baseline was built from the input.
- practice-data.csv is the source of truth; mock-input.json holds the same 24 records.
- Missing values stop the program with an error; nothing is filled in silently.

## Possible improvements
Add more distinct questions and synonyms, then re-test on questions not used to build it.
