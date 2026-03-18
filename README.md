\# भाषामाँ — BhashaMaa



> \*Named for every mother who sacrificed so their child could learn.\*



An adaptive Indic language learning system built on real learning science.



\## What Makes BhashaMaa Different



| Feature | Duolingo | BhashaMaa |

|---|---|---|

| Adaptation | Basic | Bayesian Knowledge Tracing |

| Scripts | Latin-first | Devanagari-first |

| Input | Keyboard only | Vision-based script keyboard |

| Feedback | Right/Wrong | Phoneme-level pronunciation |

| Data | Proprietary | Open research dataset |



\## Research Contribution



\- Per-word forgetting curves for Indic language learners

\- Error taxonomy: orthographic vs semantic vs interference errors  

\- Vision-based native script input (OpenCV + MediaPipe)

\- Measurable retention improvement vs random ordering



\## Architecture

```

core/

&nbsp; bkt.py          → Bayesian Knowledge Tracing engine

&nbsp; scheduler.py    → Spaced repetition scheduler

&nbsp; models.py       → Data structures



data/

&nbsp; database.py     → SQLite persistence

&nbsp; api\_client.py   → Dynamic vocabulary (MyMemory + Google Translate)

&nbsp; vocab\_loader.py → Smart loader (API → Cache → JSON fallback)



api/

&nbsp; main.py         → FastAPI backend



speech/           → wav2vec2 pronunciation scoring (coming)

cv\_keyboard/      → MediaPipe vision keyboard (coming)

```



\## Tech Stack



\- Python 3.11

\- FastAPI

\- SQLite

\- PyTorch (coming)

\- HuggingFace wav2vec2 (coming)

\- MediaPipe + OpenCV (coming)



\## Run Locally

```bash

pip install -r requirements.txt

python -m uvicorn api.main:app --reload

```



API docs: http://127.0.0.1:8000/docs



\## Research Paper



\*"BhashaMaa: Confusion-Aware Adaptive Language Learning with Vision-Based Native Script Input and Personalized Forgetting Curve Modeling"\*



Target venues: AIED 2026, EDM 2026, ACL Workshop 2026



\## Built By



Milind Bansal — CSE 3rd Year



