"""Request orchestration across the public mock STT and JSON services."""

from __future__ import annotations

from dataclasses import dataclass

from .services import MockStructuredJsonService, MockSttService


@dataclass(frozen=True)
class OrchestrationRequest:
    request_id: str
    audio_id: str
    task: str = "summary"
    language: str = "tr"
    force_invalid_json: bool = False


class InferenceOrchestrator:
    """Perform actual mock processing without making a network or model call."""

    def __init__(
        self,
        stt: MockSttService | None = None,
        llm: MockStructuredJsonService | None = None,
    ) -> None:
        self.stt = stt or MockSttService()
        self.llm = llm or MockStructuredJsonService()

    def health(self) -> dict[str, object]:
        return {
            "status": "ok",
            "service": "mock-orchestrator",
            "mode": "deterministic_mock",
            "dependencies": [self.stt.health(), self.llm.health()],
        }

    def run(self, request: OrchestrationRequest) -> dict[str, object]:
        transcript = self.stt.transcribe(request.audio_id, request.language)
        structured = self.llm.complete(transcript, request.task, request.force_invalid_json)
        return {
            "request_id": request.request_id,
            "transcript": transcript,
            "structured_output": structured,
            "success": bool(structured["json_valid"] and structured.get("schema_valid", False)),
            "mode": "deterministic_mock",
        }
