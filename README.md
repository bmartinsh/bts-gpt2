# Claude Text Generator

A small FastAPI web app that generates creative text with the Claude API
(`claude-opus-4-8`), with a single-page dark-themed UI.

> This project started as a GPT-2 fine-tuning experiment (`bts-gpt2`) and was
> refactored to use Anthropic's Claude API instead of a local GPT-2 model.
> The original training notebooks are kept for reference.

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn simple:app --reload
```

Then open http://localhost:8000.

## API

| Endpoint | Description |
|---|---|
| `GET /` | Web UI |
| `GET /generate?prompt=...&length=200&nsamples=1` | Generate text. `length` (50–500 tokens), `nsamples` (1–3 variations, generated in parallel). Returns `{"text": ["...", ...]}`. |

Errors are returned as `{"detail": "..."}` with an appropriate HTTP status
(422 refusal, 429 rate limit, 502 upstream error).

## Project layout

```
simple.py            FastAPI app + Claude API calls
templates/index.html Web UI
static/style.css     Styling
static/app.js        Frontend logic (fetch, typewriter effect, clipboard)
requirements.txt     Python dependencies
```
