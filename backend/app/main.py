"""FastAPI service. The engine itself needs no third party packages."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .core import check_answer

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"

app = FastAPI(title="GroundCheck AI", version="1.0.0")


class Source(BaseModel):
    title: str = "Source"
    text: str


class CheckRequest(BaseModel):
    answer: str
    sources: list[Source] = Field(min_length=1)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "engine": "tfidf+coverage+numbers",
            "network_calls": 0}


@app.post("/api/check")
def check(payload: CheckRequest) -> dict:
    return check_answer(payload.answer,
                        [s.model_dump() for s in payload.sources])


@app.get("/api/demo")
def demo() -> dict:
    answer = (
        "The ferry leaves every 45 minutes and an adult return ticket "
        "costs 18 dollars. Children travel free on weekends. "
        "The crossing takes two hours in rough weather."
    )
    sources = [{
        "title": "Harbour timetable",
        "text": ("The ferry to the island leaves the harbour every 45 "
                 "minutes. A return ticket costs 18 dollars for adults "
                 "and 9 dollars for children."),
    }]
    return {"answer": answer, "sources": sources,
            "result": check_answer(answer, sources)}


if FRONTEND.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(FRONTEND / "index.html")
