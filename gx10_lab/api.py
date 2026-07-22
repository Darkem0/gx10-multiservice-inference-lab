"""FastAPI services for the deterministic GX10 public demonstration."""

from __future__ import annotations

import argparse

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn

from .core import run_load_harness
from .orchestrator import InferenceOrchestrator, OrchestrationRequest
from .services import MockStructuredJsonService, MockSttService, ServiceRequestError


class TranscriptionRequest(BaseModel):
    audio_id: str = Field(min_length=1, max_length=120)
    language: str = Field(default="tr", pattern="^(tr|en)$")


class StructuredRequest(BaseModel):
    transcript: dict[str, object]
    task: str = Field(default="summary", pattern="^(summary|classification)$")
    force_invalid_json: bool = False


class OrchestrationBody(TranscriptionRequest):
    request_id: str = Field(default="api-request", min_length=1, max_length=120)
    task: str = Field(default="summary", pattern="^(summary|classification)$")
    force_invalid_json: bool = False


class LoadBody(BaseModel):
    concurrency: int
    requests: int = Field(default=24, ge=1, le=240)
    invalid_every: int = Field(default=0, ge=0)


def _error(exc: ServiceRequestError) -> HTTPException:
    return HTTPException(status_code=400, detail=str(exc))


def create_app(kind: str = "orchestrator") -> FastAPI:
    """Create a mock STT, mock LLM, or combined orchestration FastAPI app."""

    if kind not in {"stt", "llm", "orchestrator"}:
        raise ValueError("kind must be stt, llm, or orchestrator")
    app = FastAPI(title=f"GX10 {kind} mock service", version="0.2.0")
    stt = MockSttService()
    llm = MockStructuredJsonService()
    orchestrator = InferenceOrchestrator(stt=stt, llm=llm)

    @app.get("/health")
    def health() -> dict[str, object]:
        if kind == "stt":
            return stt.health()
        if kind == "llm":
            return llm.health()
        return orchestrator.health()

    if kind == "stt":
        @app.post("/v1/transcriptions")
        def transcribe(body: TranscriptionRequest) -> dict[str, object]:
            try:
                return stt.transcribe(body.audio_id, body.language)
            except ServiceRequestError as exc:
                raise _error(exc) from exc

    if kind == "llm":
        @app.post("/v1/structured")
        def structured(body: StructuredRequest) -> dict[str, object]:
            try:
                return llm.complete(body.transcript, body.task, body.force_invalid_json)
            except ServiceRequestError as exc:
                raise _error(exc) from exc

    if kind == "orchestrator":
        @app.post("/v1/run")
        def run(body: OrchestrationBody) -> dict[str, object]:
            try:
                return orchestrator.run(
                    OrchestrationRequest(
                        request_id=body.request_id,
                        audio_id=body.audio_id,
                        language=body.language,
                        task=body.task,
                        force_invalid_json=body.force_invalid_json,
                    )
                )
            except ServiceRequestError as exc:
                raise _error(exc) from exc

        @app.post("/v1/load")
        def load(body: LoadBody) -> dict[str, object]:
            try:
                return run_load_harness(body.concurrency, body.requests, body.invalid_every, orchestrator)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

    return app


def run_service(kind: str, port: int) -> None:
    uvicorn.run(create_app(kind), host="0.0.0.0", port=port)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a GX10 deterministic mock FastAPI service")
    parser.add_argument("--kind", choices=("stt", "llm", "orchestrator"), default="orchestrator")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    run_service(args.kind, args.port)


if __name__ == "__main__":
    main()
