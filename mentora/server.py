import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import engine
from .concepts import CONCEPTS
from .evaluate import sweep
from .learner import new_learner
from .question_bank import QUESTIONS_BY_ID

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"


class AnswerIn(BaseModel):
    answer: str


def create_app(precompute: bool = True) -> FastAPI:
    app = FastAPI(title="Mentora")
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

    sessions = {}
    state = {}
    if precompute:
        state["sweep"] = sweep()

    def _get_session(session_id: str):
        if session_id not in sessions:
            raise HTTPException(404, "unknown session")
        return sessions[session_id]

    @app.get("/api/meta")
    def meta():
        return {"name": "Mentora", "concepts": [{"key": c.key, "name": c.name, "prereqs": c.prereqs} for c in CONCEPTS]}

    @app.post("/api/session/new")
    def new_session():
        session_id = uuid.uuid4().hex
        sessions[session_id] = new_learner()
        return {"session_id": session_id, "mastery": sessions[session_id].mastery}

    @app.get("/api/session/{session_id}/state")
    def session_state(session_id: str):
        s = _get_session(session_id)
        return {
            "mastery": s.mastery, "current_question_id": s.current_question_id, "hint_level": s.hint_level,
            "n_attempts": len(s.history),
        }

    @app.get("/api/session/{session_id}/next_question")
    def get_next_question(session_id: str):
        s = _get_session(session_id)
        q = engine.next_question(s)
        if q is None:
            return {"done": True, "message": "All concepts mastered in this demo set."}
        return {"done": False, "question": {"id": q.id, "concept": q.concept, "difficulty": q.difficulty, "prompt": q.prompt}}

    @app.post("/api/session/{session_id}/hint")
    def get_hint(session_id: str):
        s = _get_session(session_id)
        result = engine.request_hint(s)
        if result is None:
            return {"available": False}
        return {"available": True, **result}

    @app.post("/api/session/{session_id}/answer")
    def post_answer(session_id: str, body: AnswerIn):
        s = _get_session(session_id)
        try:
            result = engine.submit_answer(s, body.answer)
        except ValueError as e:
            raise HTTPException(400, str(e))
        return result

    @app.post("/api/session/{session_id}/reveal")
    def post_reveal(session_id: str):
        s = _get_session(session_id)
        result = engine.reveal_answer(s)
        if result is None:
            raise HTTPException(400, "no active question")
        return result

    @app.get("/api/sweep")
    def get_sweep():
        if "sweep" not in state:
            state["sweep"] = sweep()
        return state["sweep"]

    if WEB_DIR.exists():
        app.mount("/web", StaticFiles(directory=str(WEB_DIR)), name="web")

        @app.get("/")
        def index():
            return RedirectResponse(url="/web/index.html")

    return app


app = create_app()
