#!/usr/bin/env python3
"""Deterministic multi-agent load ramp simulator with threshold enforcement."""

from __future__ import annotations

import argparse
import configparser
import json
import math
import random
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, List


@dataclass
class StageResult:
    agents: int
    latency_ms: float
    p95_latency_ms: float
    success_rate: float
    throughput_ops_per_sec: float
    accepted: bool

DEFAULTS: dict[str, Any] = {
    "max_agents": 10_000_000,
    "post_million_step": 1_000_000,
    "max_latency_ms": 3000.0,
    "max_p95_latency_ms": 3500.0,
    "min_success_rate": 0.994,
    "min_throughput_ops_per_sec": 100.0,
    "seed": 42,
    "sample_size": 5,
    "latency_jitter_ms": 8.0,
    "success_jitter": 0.0002,
    "output_path": "artifacts/agent-scale-ramp-report.json",
}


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


def evaluate_stage(
    agents: int,
    rng: random.Random,
    latency_jitter_ms: float,
    success_jitter: float,
) -> StageResult:
    pressure = math.log10(max(agents, 1))
    jitter = rng.uniform(-latency_jitter_ms, latency_jitter_ms)

    latency_ms = max(5.0, 22.0 + (pressure ** 3.1) * 6.4 + jitter)
    p95_latency_ms = max(latency_ms, latency_ms * (1.08 + (pressure * 0.01)) + abs(jitter * 0.35))
    success_rate = max(
        0.90,
        min(0.99995, 0.9997 - (pressure * 0.00075) + rng.uniform(-success_jitter, success_jitter)),
    )
    throughput_ops_per_sec = max(100.0, agents / max(latency_ms / 1000.0, 0.001))

    return StageResult(
        agents=agents,
        latency_ms=round(latency_ms, 3),
        p95_latency_ms=round(p95_latency_ms, 3),
        success_rate=round(success_rate, 6),
        throughput_ops_per_sec=round(throughput_ops_per_sec, 2),
        accepted=False,
    )


def aggregate_stage_samples(samples: list[StageResult]) -> StageResult:
    if not samples:
        raise ValueError("samples must not be empty")

    agents = samples[0].agents
    latency_ms = sum(sample.latency_ms for sample in samples) / len(samples)
    p95_latency_ms = max(sample.p95_latency_ms for sample in samples)
    success_rate = sum(sample.success_rate for sample in samples) / len(samples)
    throughput_ops_per_sec = sum(sample.throughput_ops_per_sec for sample in samples) / len(samples)

    return StageResult(
        agents=agents,
        latency_ms=round(latency_ms, 3),
        p95_latency_ms=round(p95_latency_ms, 3),
        success_rate=round(success_rate, 6),
        throughput_ops_per_sec=round(throughput_ops_per_sec, 2),
        accepted=False,
    )


def run_simulation(
    max_agents: int,
    post_million_step: int,
    max_latency_ms: float,
    max_p95_latency_ms: float,
    min_success_rate: float,
    min_throughput_ops_per_sec: float,
    random_seed: int,
    sample_size: int,
    latency_jitter_ms: float,
    success_jitter: float,
) -> tuple[List[StageResult], bool]:
    stages = build_stages(max_agents=max_agents, post_million_step=post_million_step)
    rng = random.Random(random_seed)

    results: list[StageResult] = []
    accepted = True

    for stage in stages:
        samples = [
            evaluate_stage(
                stage,
                rng,
                latency_jitter_ms=latency_jitter_ms,
                success_jitter=success_jitter,
            )
            for _ in range(sample_size)
        ]
        result = aggregate_stage_samples(samples)
        result.accepted = (
            (result.latency_ms <= max_latency_ms)
            and (result.p95_latency_ms <= max_p95_latency_ms)
            and (result.success_rate >= min_success_rate)
            and (result.throughput_ops_per_sec >= min_throughput_ops_per_sec)
        )
        accepted = accepted and result.accepted
        results.append(result)

    return results, accepted


def load_defaults(config_path: Path) -> dict[str, Any]:
    defaults = dict(DEFAULTS)
    if not config_path.exists():
        return defaults

    parser = configparser.ConfigParser()
    parser.read(config_path, encoding="utf-8")

    if parser.has_section("simulation"):
        defaults["max_agents"] = parser.getint("simulation", "max_agents", fallback=defaults["max_agents"])
        defaults["post_million_step"] = parser.getint(
            "simulation", "post_million_step", fallback=defaults["post_million_step"]
        )
        defaults["seed"] = parser.getint("simulation", "seed", fallback=defaults["seed"])
        defaults["sample_size"] = parser.getint("simulation", "sample_size", fallback=defaults["sample_size"])
        defaults["latency_jitter_ms"] = parser.getfloat(
            "simulation", "latency_jitter_ms", fallback=defaults["latency_jitter_ms"]
        )
        defaults["success_jitter"] = parser.getfloat(
            "simulation", "success_jitter", fallback=defaults["success_jitter"]
        )

    if parser.has_section("thresholds"):
        defaults["max_latency_ms"] = parser.getfloat(
            "thresholds", "max_latency_ms", fallback=defaults["max_latency_ms"]
        )
        defaults["max_p95_latency_ms"] = parser.getfloat(
            "thresholds", "max_p95_latency_ms", fallback=defaults["max_p95_latency_ms"]
        )
        defaults["min_success_rate"] = parser.getfloat(
            "thresholds", "min_success_rate", fallback=defaults["min_success_rate"]
        )
        defaults["min_throughput_ops_per_sec"] = parser.getfloat(
            "thresholds",
            "min_throughput_ops_per_sec",
            fallback=defaults["min_throughput_ops_per_sec"],
        )

    if parser.has_section("automation"):
        defaults["output_path"] = parser.get("automation", "output_path", fallback=defaults["output_path"])

    return defaults


def resolved_value(cli_value: Any, default_value: Any) -> Any:
    return default_value if cli_value is None else cli_value


def validate_config(args: argparse.Namespace) -> None:
    if args.max_agents < 100:
        raise ValueError("max_agents must be at least 100")
    if args.post_million_step <= 0:
        raise ValueError("post_million_step must be > 0")
    if args.max_latency_ms <= 0:
        raise ValueError("max_latency_ms must be > 0")
    if args.max_p95_latency_ms <= 0:
        raise ValueError("max_p95_latency_ms must be > 0")
    if args.max_p95_latency_ms < args.max_latency_ms:
        raise ValueError("max_p95_latency_ms must be >= max_latency_ms")
    if not 0 < args.min_success_rate <= 1:
        raise ValueError("min_success_rate must be between 0 and 1")
    if args.min_throughput_ops_per_sec <= 0:
        raise ValueError("min_throughput_ops_per_sec must be > 0")
    if args.sample_size <= 0:
        raise ValueError("sample_size must be > 0")
    if args.latency_jitter_ms < 0:
        raise ValueError("latency_jitter_ms must be >= 0")
    if args.success_jitter < 0:
        raise ValueError("success_jitter must be >= 0")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run deterministic scale-ramp simulation.")
    parser.add_argument("--config", type=Path, default=Path("ace_pipeline.ini"))
    parser.add_argument("--max-agents", type=int, default=None)
    parser.add_argument("--post-million-step", type=int, default=None)
    parser.add_argument("--max-latency-ms", type=float, default=None)
    parser.add_argument("--max-p95-latency-ms", type=float, default=None)
    parser.add_argument("--min-success-rate", type=float, default=None)
    parser.add_argument("--min-throughput-ops-per-sec", type=float, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--sample-size", type=int, default=None)
    parser.add_argument("--latency-jitter-ms", type=float, default=None)
    parser.add_argument("--success-jitter", type=float, default=None)
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Path to JSON report output.",
    )
    args = parser.parse_args()

    defaults = load_defaults(args.config)
    args.max_agents = resolved_value(args.max_agents, defaults["max_agents"])
    args.post_million_step = resolved_value(args.post_million_step, defaults["post_million_step"])
    args.max_latency_ms = resolved_value(args.max_latency_ms, defaults["max_latency_ms"])
    args.max_p95_latency_ms = resolved_value(args.max_p95_latency_ms, defaults["max_p95_latency_ms"])
    args.min_success_rate = resolved_value(args.min_success_rate, defaults["min_success_rate"])
    args.min_throughput_ops_per_sec = resolved_value(
        args.min_throughput_ops_per_sec, defaults["min_throughput_ops_per_sec"]
    )
    args.seed = resolved_value(args.seed, defaults["seed"])
    args.sample_size = resolved_value(args.sample_size, defaults["sample_size"])
    args.latency_jitter_ms = resolved_value(args.latency_jitter_ms, defaults["latency_jitter_ms"])
    args.success_jitter = resolved_value(args.success_jitter, defaults["success_jitter"])
    args.output = resolved_value(args.output, Path(defaults["output_path"]))

    validate_config(args)
    return args


def main() -> int:
    args = parse_args()

    started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    results, accepted = run_simulation(
        max_agents=args.max_agents,
        post_million_step=args.post_million_step,
        max_latency_ms=args.max_latency_ms,
        max_p95_latency_ms=args.max_p95_latency_ms,
        min_success_rate=args.min_success_rate,
        min_throughput_ops_per_sec=args.min_throughput_ops_per_sec,
        random_seed=args.seed,
        sample_size=args.sample_size,
        latency_jitter_ms=args.latency_jitter_ms,
        success_jitter=args.success_jitter,
    )

    payload = {
        "started_at": started_at,
        "config": {
            "max_agents": args.max_agents,
            "post_million_step": args.post_million_step,
            "max_latency_ms": args.max_latency_ms,
            "max_p95_latency_ms": args.max_p95_latency_ms,
            "min_success_rate": args.min_success_rate,
            "min_throughput_ops_per_sec": args.min_throughput_ops_per_sec,
            "seed": args.seed,
            "sample_size": args.sample_size,
            "latency_jitter_ms": args.latency_jitter_ms,
            "success_jitter": args.success_jitter,
            "config": str(args.config),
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
