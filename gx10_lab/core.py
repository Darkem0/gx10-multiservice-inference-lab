"""Deterministic planning and load-harness primitives with no model dependency."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import median
from typing import Iterable


@dataclass(frozen=True)
class Node:
    id: str
    unified_memory_gb: int


def memory_budget(node: Node, vllm_gb: int, reserve_gb: int = 16) -> dict[str, int | bool]:
    """Return an explicit, generic unified-memory accounting result."""
    available = node.unified_memory_gb - reserve_gb
    return {
        "node": node.id,
        "unified_memory_gb": node.unified_memory_gb,
        "reserve_gb": reserve_gb,
        "available_for_services_gb": available,
        "requested_vllm_gb": vllm_gb,
        "within_budget": vllm_gb <= available,
    }


def inventory_health(nodes: Iterable[Node]) -> list[dict[str, int | str | bool]]:
    return [
        {
            "node": node.id,
            "unified_memory_gb": node.unified_memory_gb,
            "healthy": node.unified_memory_gb >= 32,
        }
        for node in nodes
    ]


def _percentile(values: list[float], percentile: float) -> float:
    if not values:
        return 0.0
    position = round((len(values) - 1) * percentile)
    return values[position]


def run_mock_load(concurrency: int, request_count: int = 48) -> dict[str, object]:
    """Produce deterministic simulated metrics; this function performs no network inference."""
    if concurrency not in {1, 2, 4, 8, 12, 16}:
        raise ValueError("concurrency must be one of 1, 2, 4, 8, 12, 16")
    latencies = sorted(
        round(38 + concurrency * 2.7 + ((index * 17 + concurrency) % 19) * 1.4, 2)
        for index in range(request_count)
    )
    output_tokens = [48 + ((index * 11 + concurrency) % 72) for index in range(request_count)]
    invalid_json = sum(1 for index in range(request_count) if (index + concurrency) % 47 == 0)
    timeout_count = sum(1 for index in range(request_count) if concurrency >= 16 and index % 41 == 0)
    total_seconds = sum(latencies) / 1000
    return {
        "mode": "deterministic_mock",
        "concurrency": concurrency,
        "requests": request_count,
        "prompt_tokens": {"min": 24, "max": 256, "distribution": "synthetic_uniform"},
        "output_tokens": {"min": min(output_tokens), "max": max(output_tokens)},
        "latency_ms": {"p50": round(median(latencies), 2), "p95": _percentile(latencies, 0.95)},
        "throughput_output_tokens_per_second": round(sum(output_tokens) / total_seconds, 2),
        "json_validity_rate": round((request_count - invalid_json) / request_count, 4),
        "timeout_rate": round(timeout_count / request_count, 4),
        "failure_rate": round((timeout_count + invalid_json) / request_count, 4),
        "estimated_memory_gb": round(6.0 + concurrency * 0.42, 2),
    }


def run_matrix() -> list[dict[str, object]]:
    return [run_mock_load(level) for level in (1, 2, 4, 8, 12, 16)]


def comparison_candidates() -> list[dict[str, str]]:
    return [
        {"name": name, "status": "comparison_candidate_only"}
        for name in ("Atlas Inference", "SGLang", "TensorRT-LLM", "TGI", "llama.cpp", "Transformers")
    ]
