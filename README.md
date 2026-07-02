# Memory Game

A browser-based memory (matching pairs) game built with FastAPI. Flip two cards at a
time to find matching pairs; the game tracks your turns until you've matched every pair.

## Run locally

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000 in your browser.

## Deploy to Render

The app is a standard FastAPI service. On Render, use:

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

`requirements.txt` is generated from `pyproject.toml`/`uv.lock` via:

```bash
uv export --no-hashes --no-dev -o requirements.txt
```

Re-run that command whenever dependencies change.
