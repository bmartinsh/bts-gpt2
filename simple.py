import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import anthropic

app = FastAPI(title="Claude Text Generator")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# put below in terminal to launch uvicorn server
# uvicorn simple:app --reload

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/generate")
def generate(prompt: str = "Once upon a time", length: int = 200, nsamples: int = 3):
    results = []
    for _ in range(nsamples):
        message = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=length,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )
        results.append(message.content[0].text)
    return {"text": results}
