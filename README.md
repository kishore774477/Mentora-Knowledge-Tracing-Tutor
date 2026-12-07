# Mentora — Knowledge Tracing Tutor

**Day 18 of 30** — a Socratic DSA tutor: it never gives the answer outright, only a 3-step hint
ladder, while a Bayesian Knowledge Tracing (BKT) model tracks what you actually know per concept
and picks the next question — gated by a real prerequisite graph, not just difficulty.

Open: http://127.0.0.1:8270 · API docs: http://127.0.0.1:8270/docs

## What makes it different

| | A static quiz app | Mentora |
|---|---|---|
| What it tracks | Right/wrong count, or nothing | A real BKT posterior per concept — P(you know this), updated with Bayes' rule on every answer |
| Next question | Fixed order, or random | The least-mastered concept whose prerequisites are themselves mastered (a real DAG gate, not just "easy/medium/hard") |
| Hints | Often just "show answer" | A 3-step ladder that narrows toward the idea; the answer is only shown via a separate, explicit "give up" action that does *not* count as a graded attempt |
| Is the tracker any good? | Not measured | A held-out simulation measures BKT against a naive baseline with Brier score, not asserted |

## What you build (per the plan card)

- `mentora/concepts.py` — a 14-concept DSA prerequisite DAG (e.g. Binary Search Trees needs both
  Trees and Binary Search; Graphs needs Trees and Stacks & Queues).
- `mentora/bkt.py` — Bayesian Knowledge Tracing (Corbett & Anderson, 1995) implemented from scratch:
  the 4-parameter HMM update, hand-verified against a worked example in `tests/test_bkt.py`.
- `mentora/question_bank.py` — 28 questions (2 per concept), each with a 3-step Socratic hint
  ladder and flexible answer-matching (`mentora/grading.py` normalizes "O(log n)" / "o(logn)" /
  "O (log n)" to the same answer).
- `mentora/selector.py` — prerequisite-gated, mastery-targeted next-question selection.
- `mentora/evaluate.py` — a held-out simulation comparing BKT's predictive accuracy to a naive
  baseline, using Brier score.

## Quickstart

```powershell
start.bat
```
or
```powershell
cd "Mentora-Knowledge-Tracing-Tutor"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

## Run the tests

```powershell
python -m pytest -q
```
35 tests, including a hand-computed BKT update verified to 6 decimal places, the prerequisite DAG,
flexible answer grading, the next-question selector, the full session engine, and — notably — a
test that every hint in the question bank does *not* contain its own question's answer string.

## What this project found, including the parts that were less clean than hoped

- **A hint actually leaked its answer, and the test suite is what caught it.**
  `tests/test_grading_and_questions.py::test_every_question_has_three_hints_and_never_echoes_the_answer`
  checks every hint against every accepted answer string for that question. It failed on first run:
  the binary-search "sort-then-search" question's third hint stated "costs O(n log n), which
  dominates the total" — directly stating the answer, defeating the entire "never gives the answer
  outright" premise the project exists to demonstrate. Fixed by rewriting the hint to point at
  *which* step dominates without naming its complexity, and the test now guards against this
  regressing silently in the other 27 questions too.
- **BKT measurably beats a naive baseline, by a real, checked margin.** Simulating 300 synthetic
  students (hidden true knowledge state, evolving with the same learning-rate assumption BKT itself
  uses) over 12 practice opportunities each: BKT's Brier score is **0.1452** versus **0.207** for a
  baseline that just predicts the student's running average correctness rate — a measured **29.86%**
  improvement, with **99%** of simulated students' final mastery estimate correctly classifying their
  hidden true knowledge state.
- **This evaluation is a calibration check, not a real-world claim.** The simulated students learn
  at exactly the rate BKT assumes they do (same `p_transit`). A model will look strong when the
  simulation and the model share the same generative assumptions — see Limitations. The honest
  framing: this demonstrates the *implementation is correct and behaves as the math predicts*, not
  that BKT would track real students this well.

## Limitations

- **One shared BKT parameter set across all 14 concepts**, not calibrated per-skill. Real BKT
  deployments fit `p_slip`/`p_guess`/`p_transit` per skill from logged student data; this demo uses
  one representative set everywhere.
- **The held-out evaluation uses a well-specified simulator** (see above) — it validates the
  implementation's math, not real-world tracking accuracy on actual students.
- **No true Deep Knowledge Tracing (DKT)** despite being named on the plan card as an alternative —
  BKT was chosen for its transparency (an inspectable probability per skill, not an opaque neural
  sequence model), which matters more for a tutor that has to explain *why* it picked a question.
- **28 questions, 14 concepts, one subject (DSA).** The engine and grading generalize; the content
  library is intentionally small for a one-day build.
- **Session state is in-memory only**, keyed by a session ID with no persistence or login — closing
  the server loses all progress. There is no multi-user isolation beyond the session ID itself.
