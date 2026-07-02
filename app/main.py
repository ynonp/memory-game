import secrets
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.game import games, get_or_create_game, new_game

BASE_DIR = Path(__file__).resolve().parent
SESSION_COOKIE = "memory_session"

app = FastAPI(title="Memory Game")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def _session_id(request: Request) -> str | None:
    return request.cookies.get(SESSION_COOKIE)


class FlipRequest(BaseModel):
    row: int
    col: int


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    session_id = _session_id(request)
    response = templates.TemplateResponse(request, "index.html")
    if session_id is None or session_id not in games:
        session_id = secrets.token_urlsafe(16)
        new_game(session_id)
        response.set_cookie(SESSION_COOKIE, session_id, httponly=True, samesite="lax")
    return response


@app.post("/api/new")
def api_new(request: Request, response: Response):
    session_id = _session_id(request) or secrets.token_urlsafe(16)
    game = new_game(session_id)
    response.set_cookie(SESSION_COOKIE, session_id, httponly=True, samesite="lax")
    return game.state()


@app.get("/api/state")
def api_state(request: Request, response: Response):
    session_id = _session_id(request) or secrets.token_urlsafe(16)
    game = get_or_create_game(session_id)
    response.set_cookie(SESSION_COOKIE, session_id, httponly=True, samesite="lax")
    return game.state()


@app.post("/api/flip")
def api_flip(flip: FlipRequest, request: Request, response: Response):
    session_id = _session_id(request) or secrets.token_urlsafe(16)
    game = get_or_create_game(session_id)
    response.set_cookie(SESSION_COOKIE, session_id, httponly=True, samesite="lax")
    try:
        return game.flip(flip.row, flip.col)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
