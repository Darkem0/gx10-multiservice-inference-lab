"""Deterministic inventory, load-simulation, and report primitives.

The harness executes real Python request orchestration against mock services. Its
latency and throughput values are explicitly simulated so they cannot be mistaken
for GPU, network, or production measurements.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from statistics import median
from typing import Iterable
import json

from .orchestrator import InferenceOrchestrator, OrchestrationRequest


SUPPORTED_CONCURRENCY = (1, 2, 4, 8, 12, 16)


@dataclass(frozen=True)
class Node:
    """A public, generic unified-memory node description."""

    id: str
    unified_memory_gb: int
    enabled: bool = True

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("node id must not be empty")
        if self.unified_memory_gb <= 0:
            raise ValueError("unified_memory_gb must be positive")


def load_inventory(path: str | Path) -> list[Node]:
    """Load a synthetic/public inventory with validation rather than shell parsing."""

    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        entries = raw["nodes"]
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise ValueError("inventory must be valid JSON with a nodes array") from exc
    if not isinstance(entries, list) or not entries:
        raise ValueError("inventory nodes must be a non-empty array")
    try:
        return [Node(**entry) for entry in entries]
    except (TypeError, ValueError) as exc:
        raise ValueError("inventory contains an invalid node") from exc


def memory_budget(node: Node, vllm_gb: int, reserve_gb: int = 16) -> dict[str, int | str | bool]:
    """Calculate an explicit planning budget; it does not allocate hardware memory."""

    if vllm_gb < 0 or reserve_gb < 0:
        raise ValueError("memory requests and reserve must be non-negative")
    available = max(node.unified_memory_gb - reserve_gb, 0)
    return {
        "mode": "planning_only",
        "node": node.id,
        "unified_memory_gb": node.unified_memory_gb,
        "reserve_gb": reserve_gb,
        "available_for_services_gb": available,
        "requested_vllm_gb": vllm_gb,
        "within_budget": vllm_gb <= available,
    }


def inventory_health(nodes: Iterable[Node]) -> list[dict[str, int | str | bool]]:
    """Return synthetic inventory readiness checks without contacting a host."""

    return [
        {
            "node": node.id,
            "unified_memory_gb": node.unified_memory_gb,
            "enabled": node.enabled,
            "healthy": node.enabled and node.unified_memory_gb >= 32,
        }
        for node in nodes
    ]


def _percentile(values: list[float], percentile: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    position = round((len(ordered) - 1) * percentile)
    return ordered[position]


def _simulated_latency_ms(index: int, concurrency: int, result: dict[str, object]) -> float:
    """Derive a labelled simulation cost from work that was actually processed."""

    segment_count = len(result["transcript"]["segments"])  # type: ignore[index]
    validity_cost = 0 if result["structured_output"]["json_valid"] else 8  # type: ignore[index]
    jitter = (index * 17 + concurrency * 5) % 19
    return round(16.0 + concurrency * 1.8 + segment_count * 2.1 + jitter * 0.7 + validity_cost, 2)


def run_load_harness(
    concurrency: int,
    request_count: int = 24,
    invalid_every: int = 0,
    orchestrator: InferenceOrchestrator | None = None,
) -> dict[str, object]:
    """Run a concurrent deterministic workload through the mock orchestration path.

    Each request is processed by the same transcription and structured-JSON code
    that backs the FastAPI endpoints. ``invalid_every`` is an intentional fault
    injection control for failure-path tests and demonstrations.
    """

    if concurrency not in SUPPORTED_CONCURRENCY:
        raise ValueError(f"concurrency must be one of {', '.join(map(str, SUPPORTED_CONCURRENCY))}")
    if request_count <= 0:
        raise ValueError("request_count must be positive")
    if invalid_every < 0:
        raise ValueError("invalid_every must be zero or positive")

    active_orchestrator = orchestrator or InferenceOrchestrator()
    requests = [
        OrchestrationRequest(
            request_id=f"synthetic-{concurrency}-{index:03d}",
            audio_id=f"synthetic-call-{index % 5}",
            task="summary",
            force_invalid_json=invalid_every > 0 and (index + 1) % invalid_every == 0,
        )
        for index in range(request_count)
    ]
    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        results = list(executor.map(active_orchestrator.run, requests))

    simulated_latencies = [
        _simulated_latency_ms(index, concurrency, result) for index, result in enumerate(results)
    ]
    json_valid = sum(bool(result["structured_output"]["json_valid"]) for result in results)  # type: ignore[index]
    failures = request_count - json_valid
    simulated_seconds = sum(simulated_latencies) / 1000
    return {
        "mode": "simulated_mock_load",
        "measurement_notice": "All latency, throughput, and failure metrics are simulated mock values.",
        "concurrency": concurrency,
        "requests": request_count,
        "workload": {"audio_ids": 5, "task": "summary", "fault_injection_every": invalid_every or None},
        "latency_ms": {
            "p50": round(median(simulated_latencies), 2),
            "p95": _percentile(simulated_latencies, 0.95),
        },
        "throughput_requests_per_second": round(request_count / simulated_seconds, 2),
        "json_validity_rate": round(json_valid / request_count, 4),
        "failure_rate": round(failures / request_count, 4),
        "successful_requests": json_valid,
        "failed_requests": failures,
        "estimated_memory_gb": round(4.0 + concurrency * 0.35, 2),
    }


def run_matrix(request_count: int = 24) -> list[dict[str, object]]:
    """Exercise the required concurrency matrix through the real mock path."""

    return [run_load_harness(level, request_count=request_count) for level in SUPPORTED_CONCURRENCY]


def render_benchmark_card(matrix: Iterable[dict[str, object]]) -> str:
    """Render a Markdown template populated from a completed simulated workload."""

    rows = list(matrix)
    lines = [
        "# Simulated Benchmark Card",
        "",
        "> Generated by `python -m gx10_lab benchmark-card`. Values below are simulated mock "
        "workload values, not hardware or production benchmark results.",
        "",
        "| Concurrency | p50 ms | p95 ms | Simulated req/s | JSON validity | Failure rate |",
        "| ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        latency = row["latency_ms"]  # type: ignore[assignment]
        lines.append(
            "| {concurrency} | {p50:.2f} | {p95:.2f} | {throughput:.2f} | {validity:.2%} | {failure:.2%} |".format(
                concurrency=row["concurrency"],
                p50=latency["p50"],  # type: ignore[index]
                p95=latency["p95"],  # type: ignore[index]
                throughput=row["throughput_requests_per_second"],
                validity=row["json_validity_rate"],
                failure=row["failure_rate"],
            )
        )
    lines.extend(
        [
            "",
            "## Reproduction template",
            "",
            "Record model/runtime version, workload source, context policy, warm-up, device telemetry, "
            "and the exact hardware/software revision before publishing any real result.",
        ]
    )
    return "\n".join(lines) + "\n"


def comparison_candidates() -> list[dict[str, str]]:
    return [
        {"name": name, "status": "adapter_or_comparison_boundary"}
        for name in ("Atlas Inference", "SGLang", "TensorRT-LLM", "TGI", "llama.cpp", "Transformers")
    ]
