"""CLI for the runnable deterministic GX10 mock vertical slice."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .api import run_service
from .core import (
    Node,
    inventory_health,
    load_inventory,
    memory_budget,
    render_benchmark_card,
    run_load_harness,
    run_matrix,
)
from .orchestrator import InferenceOrchestrator, OrchestrationRequest


def _write_or_print(payload: str, output: str | None) -> None:
    if output:
        target = Path(output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(payload, encoding="utf-8")
        print(f"wrote {target}")
    else:
        print(payload)


def _json(payload: object, output: str | None) -> None:
    _write_or_print(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", output)


def build_demo(request_count: int = 12) -> dict[str, object]:
    """Run the actual public mock path and collect a presentation-ready result."""

    orchestrator = InferenceOrchestrator()
    request = OrchestrationRequest(
        request_id="demo-request", audio_id="synthetic-stereo-session", task="summary"
    )
    matrix = run_matrix(request_count=request_count)
    return {
        "mode": "deterministic_mock_demo",
        "notice": "All load metrics below are simulated mock values, not hardware benchmarks.",
        "orchestration_result": orchestrator.run(request),
        "inventory": inventory_health(load_inventory("fixtures/nodes.json")),
        "memory_budget": memory_budget(Node("generic-gx10", 128), vllm_gb=80, reserve_gb=16),
        "load_matrix": matrix,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="GX10 deterministic multiservice inference lab")
    sub = parser.add_subparsers(dest="command", required=True)

    demo = sub.add_parser("demo", help="run the full mock vertical slice")
    demo.add_argument("--requests", type=int, default=12)
    demo.add_argument("--output")

    load = sub.add_parser("load", help="run one simulated concurrent workload")
    load.add_argument("--concurrency", type=int, required=True)
    load.add_argument("--requests", type=int, default=24)
    load.add_argument("--invalid-every", type=int, default=0)
    load.add_argument("--output")

    matrix = sub.add_parser("matrix", help="run all required concurrency levels")
    matrix.add_argument("--requests", type=int, default=24)
    matrix.add_argument("--output")

    inventory = sub.add_parser("inventory", help="validate a node inventory")
    inventory.add_argument("--file", default="fixtures/nodes.json")
    inventory.add_argument("--output")

    budget = sub.add_parser("budget", help="validate a unified-memory budget")
    budget.add_argument("--node", default="generic-node")
    budget.add_argument("--memory-gb", type=int, default=128)
    budget.add_argument("--vllm-gb", type=int, default=80)
    budget.add_argument("--reserve-gb", type=int, default=16)
    budget.add_argument("--output")

    card = sub.add_parser("benchmark-card", help="generate a simulated benchmark-card template")
    card.add_argument("--requests", type=int, default=24)
    card.add_argument("--output")

    service = sub.add_parser("service", help="run a FastAPI mock service")
    service.add_argument("--kind", choices=("stt", "llm", "orchestrator"), default="orchestrator")
    service.add_argument("--port", type=int, default=8080)

    args = parser.parse_args()
    if args.command == "demo":
        _json(build_demo(args.requests), args.output)
    elif args.command == "load":
        _json(run_load_harness(args.concurrency, args.requests, args.invalid_every), args.output)
    elif args.command == "matrix":
        _json({"matrix": run_matrix(args.requests)}, args.output)
    elif args.command == "inventory":
        _json({"health": inventory_health(load_inventory(args.file))}, args.output)
    elif args.command == "budget":
        _json(memory_budget(Node(args.node, args.memory_gb), args.vllm_gb, args.reserve_gb), args.output)
    elif args.command == "benchmark-card":
        _write_or_print(render_benchmark_card(run_matrix(args.requests)), args.output)
    else:
        run_service(args.kind, args.port)
