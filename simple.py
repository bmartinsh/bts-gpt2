import asyncio

import anthropic
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

MODEL = "claude-opus-4-8"

app = FastAPI(title="Claude Text Generator")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Resolves credentials from the environment (ANTHROPIC_API_KEY, auth token,
# or an `ant auth login` profile) — no key handling needed here.
client = anthropic.AsyncAnthropic()

# put below in terminal to launch uvicorn server
# uvicorn simple:app --reload


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


async def generate_one(prompt: str, length: int) -> str:
    message = await client.messages.create(
        model=MODEL,
        max_tokens=length,
        system=(
            "You are a creative writing assistant. Continue or respond to the "
            "user's prompt with engaging, well-crafted text. Vary your phrasing "
            "and structure so repeated requests produce distinct results."
        ),
        messages=[{"role": "user", "content": prompt}],
    )
    if message.stop_reason == "refusal":
        raise HTTPException(status_code=422, detail="The model declined this prompt.")
    return "".join(block.text for block in message.content if block.type == "text")


@app.get("/generate")
async def generate(
    prompt: str = Query("Once upon a time", min_length=1, max_length=4000),
    length: int = Query(200, ge=50, le=500),
    nsamples: int = Query(1, ge=1, le=3),
):
    try:
        results = await asyncio.gather(
            *(generate_one(prompt, length) for _ in range(nsamples))
        )
    except anthropic.AuthenticationError:
        raise HTTPException(status_code=500, detail="Server is missing a valid ANTHROPIC_API_KEY.")
    except anthropic.RateLimitError:
        raise HTTPException(status_code=429, detail="Rate limited — please wait a moment and retry.")
    except anthropic.APIConnectionError:
        raise HTTPException(status_code=502, detail="Could not reach the Claude API.")
    except anthropic.APIStatusError as e:
        raise HTTPException(status_code=502, detail=f"Claude API error ({e.status_code}).")
    return {"text": list(results)}
