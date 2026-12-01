![CI](https://github.com/BANSALMILIND/BhashaMaa/actions/workflows/ci.yml/badge.svg)

# भाषामाँ — BhashaMaa

*Named for every mother who sacrificed so their child could learn.*

An adaptive Indic language learning system. It models what a learner knows about each word with Bayesian Knowledge Tracing (BKT) and uses that belief to decide what to practise next and when to review it.

## How it works

1. A student answers a question about a word.
2. `core/bkt.py` updates the probability that the student knows that word (Bayes' rule, then a learning step).
3. `core/scheduler.py` picks the next review time from that probability (minutes for weak words, a week for mastered ones).
4. Weakest words are shown first.

**Mastery rule:** a word counts as mastered only when `p_know >= 0.85`, it has been seen at least 3 times, and the current streak is at least 2. One lucky answer never counts.

**Review schedule:**

| p_know | Next review |
|---|---|
| < 0.30 | 10 minutes |
| 0.30 – 0.50 | 1 hour |
| 0.50 – 0.70 | 1 day |
| 0.70 – 0.85 | 3 days |
| >= 0.85 | 1 week |

## Architecture

```
core/
  bkt.py          Bayesian Knowledge Tracing engine
  scheduler.py    Spaced repetition scheduler
  models.py       Data structures (StudentWordState, Word, ...)

data/
  database.py     SQLite persistence
  api_client.py   Dynamic vocabulary (MyMemory + Google Translate)
  vocab_loader.py Loader: API -> cache -> JSON fallback

api/
  main.py         FastAPI backend

speech/           Pronunciation scoring with wav2vec2 (in progress)
cv_keyboard/      MediaPipe gesture keyboard for Devanagari input (in progress)
tests/            pytest suite
scripts/          Manual checks and one-off scripts
```

## Run locally

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac/Linux
pip install -r requirements.txt
python -m uvicorn api.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Tests

```bash
python -m pytest -q
```

30 tests run on every push through GitHub Actions. They cover:
- BKT updates checked against hand-computed values (one correct answer from the defaults gives exactly 0.5000)
- Invariants under 300 random parameter sets (`p_know` stays within [0, 0.99])
- Mastery and review-schedule boundaries (exactly 0.85 is mastered, 0.84 is not)
- Scheduler behaviour

## Design decisions and known limitations

- **BKT parameters are fixed defaults** (`p_learn=0.05`, `p_guess=0.25`, `p_slip=0.10`, initial `p_know=0.20`), not fitted per student or per word yet.
- **`p_know` is capped at 0.99** so the model never claims certainty.
- **Division by zero** is possible in `update_knowledge` only if `p_know` and `p_guess` are both 0; the defaults cannot reach this. It is documented in a test.
- **Cold start:** every new word starts at the same prior.
- **Vocabulary** comes from external translation APIs, cached in SQLite, with a JSON fallback when offline.

## Roadmap

- [ ] Validate the BKT implementation: parameter recovery on simulated students, and next-answer AUC against pyBKT on a public dataset
- [ ] Compare adaptive vs fixed-interval review on simulated learners
- [ ] API tests: authentication, per-user data isolation, concurrent writes
- [ ] Load test (Locust) and deployment with Docker
- [ ] Pilot study with real learners (pre-test, session, post-test)
- [ ] Gesture keyboard benchmark (FPS, latency, error rate)
- [ ] Pronunciation scoring evaluation

<!--
Add a "Results" table here ONLY after each number comes from a script in this repo that anyone can re-run:
| Experiment | Result | Script |
|---|---|---|
| BKT parameter recovery (N=1000 simulated students) | mean abs error: ... | bkt_recovery.py |
-->

## Built by

Milind Bansal — B.Tech CSE, VIT-AP University
