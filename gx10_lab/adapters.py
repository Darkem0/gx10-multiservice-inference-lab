"""Optional runtime adapter interfaces.

These interfaces make extension contracts visible without downloading a model,
calling a configured endpoint, or requiring a GPU in the public demo.
"""

from __future__ import annotations

from typing import Protocol


class SttAdapter(Protocol):
    """Contract shared by the mock and optional Faster-Whisper adapters."""

    name: str

    def transcribe(self, audio_id: str, language: str = "tr") -> dict[str, object]: ...

    def health(self) -> dict[str, object]: ...


class StructuredJsonAdapter(Protocol):
    """Contract shared by the mock and optional OpenAI-compatible vLLM adapters."""

    name: str

    def complete(
        self, transcript: dict[str, object], task: str, force_invalid_json: bool = False
    ) -> dict[str, object]: ...

    def health(self) -> dict[str, object]: ...


class OptionalAdapterBoundary:
    """A non-networking status object for a runtime selected outside this repository."""

    def __init__(self, name: str, configured: bool = False) -> None:
        self.name = name
        self.configured = configured

    def health(self) -> dict[str, object]:
        return {
            "adapter": self.name,
            "mode": "optional_boundary",
            "configured": self.configured,
            "network_called": False,
        }


class FasterWhisperAdapter(OptionalAdapterBoundary):
    """Boundary for an externally installed Faster-Whisper runtime."""

    def __init__(self, configured: bool = False) -> None:
        super().__init__("Faster-Whisper", configured)


class OpenAICompatibleVllmAdapter(OptionalAdapterBoundary):
    """Boundary for an externally configured vLLM OpenAI-compatible endpoint."""

    def __init__(self, configured: bool = False) -> None:
        super().__init__("OpenAI-compatible vLLM", configured)


def comparison_adapter_set() -> list[OptionalAdapterBoundary]:
    return [
        FasterWhisperAdapter(),
        OpenAICompatibleVllmAdapter(),
        *(OptionalAdapterBoundary(name) for name in (
            "Atlas Inference",
            "SGLang",
            "TensorRT-LLM",
            "TGI",
            "llama.cpp",
            "Transformers",
        )),
    ]
