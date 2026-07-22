"""Adapter boundaries for optional local or remote inference runtimes.

The public demo never instantiates a real model adapter. These small classes make
the comparison contract explicit without shipping a model, endpoint, or secret.
"""

from __future__ import annotations

from typing import Protocol


class InferenceAdapter(Protocol):
    name: str

    def health(self) -> dict[str, object]:
        """Return a redacted health summary."""


class ComparisonAdapter:
    def __init__(self, name: str, endpoint_configured: bool = False) -> None:
        self.name = name
        self.endpoint_configured = endpoint_configured

    def health(self) -> dict[str, object]:
        return {
            "adapter": self.name,
            "mode": "optional_boundary",
            "endpoint_configured": self.endpoint_configured,
            "network_called": False,
        }


class FasterWhisperAdapter(ComparisonAdapter):
    def __init__(self, model_configured: bool = False) -> None:
        super().__init__("Faster-Whisper", endpoint_configured=model_configured)


class OpenAICompatibleVllmAdapter(ComparisonAdapter):
    def __init__(self, endpoint_configured: bool = False) -> None:
        super().__init__("OpenAI-compatible vLLM", endpoint_configured=endpoint_configured)


def comparison_adapter_set() -> list[ComparisonAdapter]:
    return [
        OpenAICompatibleVllmAdapter(),
        FasterWhisperAdapter(),
        *(ComparisonAdapter(name) for name in (
            "Atlas Inference",
            "SGLang",
            "TensorRT-LLM",
            "TGI",
            "llama.cpp",
            "Transformers",
        )),
    ]
