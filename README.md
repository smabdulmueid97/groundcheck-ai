![GroundCheck AI](docs/banner.svg)

# GroundCheck AI

[![CI](https://github.com/smabdulmueid97/groundcheck-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/smabdulmueid97/groundcheck-ai/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
![Licence MIT](https://img.shields.io/badge/licence-MIT-green)
![Network calls 0](https://img.shields.io/badge/network%20calls-0-lightgrey)

An AI answer can cite three documents and still invent the fourth sentence. GroundCheck splits the answer into sentences, matches each sentence against the source documents, and labels it supported, partial or unsupported with the closest evidence sentence shown underneath.

![Demo output from the ferry example](docs/demo.png)

The image above comes from `backend/scripts/make_demo_image.py` running the ferry example in `examples/sample.json`, where 1 of 3 sentences is supported and groundedness comes out at 33.3 percent.

## Install in 30 seconds

The engine uses only the Python standard library, so the command line demo runs with no install step at all on Python 3.12.

```bash
git clone https://github.com/smabdulmueid97/groundcheck-ai.git
cd groundcheck-ai
python3 backend/scripts/demo.py examples/sample.json
```

The web page needs FastAPI and Uvicorn, which take about 30 seconds to install in a fresh virtual environment.

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
.venv/bin/python -m uvicorn app.main:app --app-dir backend --port 8000
```

Open `http://localhost:8000` and the ferry example loads with its verdicts already computed. Docker works too, with `docker compose up` serving the same page on port 8000.

## Use it

- Paste an answer and one source document into the page, then press the check button.
- Call `POST /api/check` with `answer` and a `sources` list of `title` and `text` objects when a script needs the verdicts as JSON.
- Call `GET /api/demo` for the ferry example and `GET /health` for a plain status check that reports 0 network calls.
- Run `python3 backend/scripts/evaluate.py` to rescore the engine on the 72 labelled claims and rewrite `results.json`.

## How it works

```mermaid
flowchart LR
    A[AI answer] --> B[Sentence splitter]
    C[Source documents] --> D[Evidence units<br/>sentences and sentence pairs]
    B --> E[TF-IDF cosine<br/>plus word coverage]
    D --> E
    E --> F[Number check<br/>and negation check]
    F --> G[Supported, partial<br/>or unsupported]
```

- Evidence units are single source sentences plus adjacent sentence pairs, because a claim often joins a fact from one sentence with a condition from the next.
- Each claim scores 0.55 times TF-IDF cosine similarity plus 0.45 times content word coverage against its closest evidence unit.
- A number that appears in the claim and in no source document cuts the score to 45 percent of its value, so an invented price of 25 dollars cannot pass as supported.
- Two or more content words that appear in no source, covering at least 25 percent of the claim, cap the verdict at partial.
- A negation mismatch between claim and evidence, such as "does not leave" against "leaves", cuts the score to 55 percent of its value.

## Specs

- Benchmark: 72 labelled claims, built from 24 invented source passages with one supported, one partial and one unsupported claim each, stored in `backend/data/benchmark.json`.
- Accuracy on that benchmark: 61 of 72 correct, which is 84.7 percent, with supported recall 20 of 24, partial recall 22 of 24 and unsupported recall 19 of 24.
- Tests: 17 tests pass under `python -m unittest discover -s backend/tests`, covering the sentence splitter, number handling, verdicts, negation, the API and the demo endpoint.
- Dependencies: none for the engine and command line, FastAPI plus Uvicorn plus httpx for the web page and API tests.
- Data: every benchmark passage and the ferry example were written for this project, so no real document, customer text or private answer is reproduced anywhere in the repository.

## Rules

- Verdicts describe support in the supplied sources only, never truth in the wider world, because a claim can be true and still absent from the documents given.
- The benchmark is hand written and small at 72 claims, so 84.7 percent measures this set and should not be quoted as performance on real retrieval answers.
- Synonyms hurt coverage, since "roughly 8000 runners joined" shares fewer exact words with its source than a copied sentence does, and 4 of the 24 supported claims were marked partial for that reason.
- Numbers written as words, such as "two hours", are not compared against digits in the source, which is one reason the ferry crossing claim scores 0.00 rather than being caught by the number check.
- Nothing is stored and nothing leaves the machine, because the engine makes 0 network calls and the API keeps no history between requests.

## Layout

- `backend/app/core.py` holds the engine: sentence splitting, TF-IDF, coverage, number and negation checks, verdicts.
- `backend/app/main.py` serves the FastAPI endpoints and the static page in `frontend/`.
- `backend/scripts/` holds the demo, the benchmark builder, the evaluator and the demo image renderer.
- `backend/data/benchmark.json` holds the 72 labelled claims, and `results.json` holds the latest measured scores.
- `frontend/` holds one HTML page, one stylesheet and one script, with no build step and no framework.
- `examples/` holds the ferry input and its expected output, and `docs/` holds the banner and the demo image.

Built by S M Abdul Mueid. MIT licence, see `LICENSE`.
