from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import Node, inventory_health, memory_budget, run_matrix, run_mock_load


def _nodes_from_file(path: str) -> list[Node]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Node(**item) for item in raw["nodes"]]


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic multiservice inference-lab demo")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo")
    health = sub.add_parser("health")
    health.add_argument("--inventory", required=True)
    load = sub.add_parser("load")
    load.add_argument("--concurrency", type=int, required=True)
    budget = sub.add_parser("budget")
    budget.add_argument("--memory-gb", type=int, default=128)
    budget.add_argument("--vllm-gb", type=int, default=80)
    args = parser.parse_args()

    if args.command == "demo":
        print(json.dumps({"matrix": run_matrix()}, indent=2))
    elif args.command == "health":
        print(json.dumps({"health": inventory_health(_nodes_from_file(args.inventory))}, indent=2))
    elif args.command == "load":
        print(json.dumps(run_mock_load(args.concurrency), indent=2))
    else:
        print(json.dumps(memory_budget(Node("generic-node", args.memory_gb), args.vllm_gb), indent=2))
