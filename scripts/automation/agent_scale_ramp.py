#!/usr/bin/env python3
"""Deterministic multi-agent load ramp simulator with threshold enforcement."""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, List


@dataclass
class StageResult:
    agents: int
    latency_ms: float
    success_rate: float
    throughput_ops_per_sec: float
    accepted: bool


def build_stages(max_agents: int, post_million_step: int) -> List[int]:
    if max_agents < 100:
        raise ValueError("max_agents must be at least 100")

    stages: list[int] = []
    current = 100
    while current <= min(max_agents, 1_000_000):
        stages.append(current)
        current *= 10

    if stages[-1] != min(max_agents, 1_000_000):
        stages.append(min(max_agents, 1_000_000))

    if max_agents > 1_000_000:
        current = 1_000_000 + post_million_step
        while current <= max_agents:
            stages.append(current)
            current += post_million_step
        if stages[-1] != max_agents:
            stages.append(max_agents)

    # De-duplicate while preserving order.
    deduped: list[int] = []
    seen = set()
    for stage in stages:
        if stage not in seen:
            deduped.append(stage)
            seen.add(stage)

    return deduped


def evaluate_stage(agents: int, rng: random.Random) -> StageResult:
    pressure = math.log10(max(agents, 1))
    jitter = rng.uniform(-8.0, 8.0)

    latency_ms = max(5.0, 22.0 + (pressure ** 3.1) * 6.4 + jitter)
    success_rate = max(0.90, min(0.99995, 0.9997 - (pressure * 0.00075) + rng.uniform(-0.0002, 0.0002)))
    throughput_ops_per_sec = max(100.0, agents / max(latency_ms / 1000.0, 0.001))

    return StageResult(
        agents=agents,
        latency_ms=round(latency_ms, 3),
        success_rate=round(success_rate, 6),
        throughput_ops_per_sec=round(throughput_ops_per_sec, 2),
        accepted=False,
    )


def run_simulation(
    max_agents: int,
    post_million_step: int,
    max_latency_ms: float,
    min_success_rate: float,
    random_seed: int,
) -> tuple[List[StageResult], bool]:
    stages = build_stages(max_agents=max_agents, post_million_step=post_million_step)
    rng = random.Random(random_seed)

    results: list[StageResult] = []
    accepted = True

    for stage in stages:
        result = evaluate_stage(stage, rng)
        result.accepted = (result.latency_ms <= max_latency_ms) and (result.success_rate >= min_success_rate)
        accepted = accepted and result.accepted
        results.append(result)

    return results, accepted


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run deterministic scale-ramp simulation.")
    parser.add_argument("--max-agents", type=int, default=10_000_000_000)
    parser.add_argument("--post-million-step", type=int, default=1_000_000)
    parser.add_argument("--max-latency-ms", type=float, default=3000.0)
    parser.add_argument("--min-success-rate", type=float, default=0.994)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("artifacts/agent-scale-ramp-report.json"),
        help="Path to JSON report output.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    results, accepted = run_simulation(
        max_agents=args.max_agents,
        post_million_step=args.post_million_step,
        max_latency_ms=args.max_latency_ms,
        min_success_rate=args.min_success_rate,
        random_seed=args.seed,
    )

    payload = {
        "started_at": started_at,
        "config": {
            "max_agents": args.max_agents,
            "post_million_step": args.post_million_step,
            "max_latency_ms": args.max_latency_ms,
            "min_success_rate": args.min_success_rate,
            "seed": args.seed,
        },
        "summary": {
            "stage_count": len(results),
            "first_stage_agents": results[0].agents,
            "final_stage_agents": results[-1].agents,
            "all_thresholds_passed": accepted,
        },
        "stages": [asdict(result) for result in results],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"Wrote report: {args.output}")
    print(f"Stages: {len(results)}")
    print(f"Final stage: {results[-1].agents:,} agents")
    print(f"Threshold status: {'PASS' if accepted else 'FAIL'}")

    return 0 if accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
