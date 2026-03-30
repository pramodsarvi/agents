"""
FastAPI app exposing CrewAI-only NL-to-SQL workflows.
"""

from __future__ import annotations

import asyncio
import json
import queue
import threading
import time
from typing import Any, AsyncGenerator, Dict, List, Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse

from src.agents import create_all_pipeline_agents
from src.auth import AuthError, auth_manager
from src.memory.manager import SessionManager
from src.utils import trace_logger
from src.workflows import CrewAIChatWorkflow


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1)
    session_id: str
    include_analysis: bool = False
    include_visualization: bool = False


class AuthRequest(BaseModel):
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=8)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class QueryResponse(BaseModel):
    question: str
    answer: str
    sql_query: str
    execution_time: float
    session_id: str
    trace_id: str
    stages_executed: List[str]


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class SessionHistoryResponse(BaseModel):
    session_id: str
    title: str
    turns: List[Dict[str, Any]]


class SessionResponse(BaseModel):
    session_id: str
    title: str
    created_at: float
    updated_at: float


auth_scheme = HTTPBearer(auto_error=False)


def should_analyze(question: str) -> bool:
    triggers = ("analyze", "trend", "pattern", "insight", "compare", "statistics", "breakdown", "why", "explain")
    return any(keyword in question.lower() for keyword in triggers)


def should_visualize(question: str) -> bool:
    triggers = ("chart", "graph", "plot", "visualize", "dashboard", "show me")
    return any(keyword in question.lower() for keyword in triggers)


app = FastAPI(
    title="PostgreSQL NL-to-SQL API",
    description="Authenticated CrewAI-based NL-to-SQL workflow for PostgreSQL",
    version="2.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


agents = create_all_pipeline_agents()
workflow = CrewAIChatWorkflow(agents)


@app.get("/", include_in_schema=False)
async def root() -> Dict[str, Any]:
    return {
        "service": "warehouse-ai-api",
        "transport": "http+sse",
        "message": "Use the API endpoints directly or connect from the separate Streamlit client.",
    }


def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(auth_scheme)) -> Dict[str, Any]:
    if not credentials:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        return auth_manager.verify_token(credentials.credentials)
    except AuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", service="postgres-nl2sql-api", version="2.1.0")


@app.post("/api/auth/register", response_model=AuthResponse)
async def register(request: AuthRequest) -> AuthResponse:
    try:
        user = auth_manager.create_user(request.username, request.password)
        token = auth_manager.create_token(user)
        return AuthResponse(access_token=token, user=user)
    except AuthError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/auth/login", response_model=AuthResponse)
async def login(request: AuthRequest) -> AuthResponse:
    try:
        user = auth_manager.authenticate(request.username, request.password)
        token = auth_manager.create_token(user)
        return AuthResponse(access_token=token, user=user)
    except AuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.get("/api/auth/me")
async def me(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    return {"user": user}


@app.get("/api/sessions", response_model=List[SessionResponse])
async def list_sessions(user: Dict[str, Any] = Depends(get_current_user)) -> List[SessionResponse]:
    return [SessionResponse(**session) for session in auth_manager.list_sessions(user["id"])]


@app.post("/api/sessions", response_model=SessionResponse)
async def new_session(user: Dict[str, Any] = Depends(get_current_user)) -> SessionResponse:
    session = auth_manager.create_session(user["id"])
    return SessionResponse(**session)


@app.get("/api/session/{session_id}/history", response_model=SessionHistoryResponse)
async def get_session_history(session_id: str, user: Dict[str, Any] = Depends(get_current_user)) -> SessionHistoryResponse:
    session = auth_manager.ensure_session_access(user["id"], session_id)
    return SessionHistoryResponse(session_id=session_id, title=session["title"], turns=SessionManager.get_history(session_id))


@app.post("/api/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest, user: Dict[str, Any] = Depends(get_current_user)) -> QueryResponse:
    start_time = time.time()
    trace_id = trace_logger.create_trace_id()
    include_analysis = request.include_analysis or should_analyze(request.question)
    include_viz = request.include_visualization or should_visualize(request.question)

    try:
        auth_manager.ensure_session_access(user["id"], request.session_id)
        trace_logger.log_event(
            "api.request",
            trace_id=trace_id,
            endpoint="/api/query",
            user_id=user["id"],
            session_id=request.session_id,
            question=request.question,
            include_analysis=include_analysis,
            include_visualization=include_viz,
        )
        result = await workflow.run(
            question=request.question,
            session_id=request.session_id,
            include_analysis=include_analysis,
            include_visualization=include_viz,
            on_event=None,
            trace_id=trace_id,
        )
        auth_manager.update_session_title(user["id"], request.session_id, request.question)
    except ValueError as exc:
        trace_logger.log_event(
            "api.request_error",
            trace_id=trace_id,
            endpoint="/api/query",
            error=str(exc),
            duration_ms=round((time.time() - start_time) * 1000, 2),
        )
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        trace_logger.log_event(
            "api.request_error",
            trace_id=trace_id,
            endpoint="/api/query",
            error=str(exc),
            duration_ms=round((time.time() - start_time) * 1000, 2),
        )
        raise HTTPException(status_code=500, detail=f"Workflow error: {exc}") from exc

    trace_logger.log_event(
        "api.request_complete",
        trace_id=trace_id,
        endpoint="/api/query",
        duration_ms=round((time.time() - start_time) * 1000, 2),
        stages_executed=result.stages_executed,
    )

    return QueryResponse(
        question=result.question,
        answer=result.answer,
        sql_query=result.sql_query,
        execution_time=round(time.time() - start_time, 2),
        session_id=request.session_id,
        trace_id=trace_id,
        stages_executed=result.stages_executed,
    )


@app.post("/api/query/stream")
async def stream_endpoint(request: QueryRequest, user: Dict[str, Any] = Depends(get_current_user)):
    event_queue: queue.Queue = queue.Queue()
    trace_id = trace_logger.create_trace_id()
    include_analysis = request.include_analysis or should_analyze(request.question)
    include_viz = request.include_visualization or should_visualize(request.question)
    auth_manager.ensure_session_access(user["id"], request.session_id)

    def run_pipeline() -> None:
        try:
            trace_logger.log_event(
                "api.request",
                trace_id=trace_id,
                endpoint="/api/query/stream",
                user_id=user["id"],
                session_id=request.session_id,
                question=request.question,
                include_analysis=include_analysis,
                include_visualization=include_viz,
            )
            asyncio.run(
                workflow.run(
                    question=request.question,
                    session_id=request.session_id,
                    include_analysis=include_analysis,
                    include_visualization=include_viz,
                    on_event=event_queue.put,
                    trace_id=trace_id,
                )
            )
            auth_manager.update_session_title(user["id"], request.session_id, request.question)
            trace_logger.log_event(
                "api.request_complete",
                trace_id=trace_id,
                endpoint="/api/query/stream",
            )
        except Exception as exc:
            trace_logger.log_event(
                "api.request_error",
                trace_id=trace_id,
                endpoint="/api/query/stream",
                error=str(exc),
            )
            event_queue.put({"stage": "error", "status": "error", "message": str(exc)})

    async def event_generator() -> AsyncGenerator[str, None]:
        thread = threading.Thread(target=run_pipeline, daemon=True)
        thread.start()

        while True:
            try:
                event = event_queue.get(timeout=0.1)
                yield json.dumps(event)
                if event.get("stage") in {"final", "error"}:
                    break
            except queue.Empty:
                await asyncio.sleep(0.1)

        thread.join(timeout=1.0)

    return EventSourceResponse(
        event_generator(),
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.api.app_flow:app", host="0.0.0.0", port=8000, reload=True)
