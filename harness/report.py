#!/usr/bin/env python3
"""Aggregate reports/*.json for a task into a Markdown summary.

Usage:
    python harness/report.py --task rename-class
    python harness/report.py --task rename-class > reports/rename-class-summary.md
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def mean_or_none(values: list) -> float | None:
    values = [v for v in values if v is not None]
    return statistics.mean(values) if values else None


def fmt(value, digits=0, prefix="", suffix=""):
    if value is None:
        return "n/a"
    return f"{prefix}{value:.{digits}f}{suffix}"


def summarize(runs: list[dict]) -> dict:
    n = len(runs)
    passed = sum(1 for r in runs if r.get("score", {}).get("passed"))
    durations = [r.get("duration_s") for r in runs]
    costs = [r.get("agent", {}).get("total_cost_usd") for r in runs]
    tokens_in = [r.get("agent", {}).get("usage", {}).get("input_tokens") for r in runs]
    tokens_out = [r.get("agent", {}).get("usage", {}).get("output_tokens") for r in runs]
    cache_read = [r.get("agent", {}).get("usage", {}).get("cache_read_input_tokens") for r in runs]
    turns = [r.get("agent", {}).get("num_turns") for r in runs]
    skill_used = sum(1 for r in runs if "Skill" in r.get("tool_calls", []))
    mcp_used = sum(1 for r in runs if any(t.startswith("mcp__") for t in r.get("tool_calls", [])))
    return {
        "n": n,
        "pass_rate": passed / n if n else None,
        "duration_s": mean_or_none(durations),
        "cost_usd": mean_or_none(costs),
        "tokens_in": mean_or_none(tokens_in),
        "tokens_out": mean_or_none(tokens_out),
        "cache_read": mean_or_none(cache_read),
        "turns": mean_or_none(turns),
        "skill_rate": skill_used / n if n else None,
        "mcp_rate": mcp_used / n if n else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, help="task id, e.g. rename-class")
    args = ap.parse_args()

    reports_dir = REPO_ROOT / "reports"
    runs_by_condition: dict[str, list[dict]] = {}
    for path in sorted(reports_dir.glob(f"{args.task}-*.json")):
        report = json.loads(path.read_text())
        runs_by_condition.setdefault(report["condition"], []).append(report)
    # baseline-pool/<task>/<hash>/ holds baselines reused across treatment
    # iterations (see --baseline-pool-min in run.py) -- fold every hash's
    # baselines in too, alongside any ad-hoc reports/<task>-baseline-*.json.
    pool_root = reports_dir / "baseline-pool" / args.task
    if pool_root.exists():
        for path in sorted(pool_root.glob(f"*/{args.task}-baseline-*.json")):
            report = json.loads(path.read_text())
            runs_by_condition.setdefault(report["condition"], []).append(report)

    if not runs_by_condition:
        print(f"No reports found for task '{args.task}' in {reports_dir}")
        return

    baseline_hashes = {r.get("task_hash") for r in runs_by_condition.get("baseline", []) if r.get("task_hash")}
    treatment_hashes = {r.get("task_hash") for r in runs_by_condition.get("treatment", []) if r.get("task_hash")}
    if baseline_hashes and treatment_hashes and baseline_hashes != treatment_hashes:
        print(
            f"WARNING: baseline task_hash(es) {baseline_hashes} differ from "
            f"treatment task_hash(es) {treatment_hashes} -- the task content "
            "changed between when these were run, comparison may not be valid.",
            file=sys.stderr,
        )

    print(f"# Benchmark report: {args.task}\n")
    print("| condition | runs | pass rate | avg duration | avg cost | avg tokens in | avg tokens out | avg cache read | avg turns | skill used | mcp used |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for condition in sorted(runs_by_condition):
        s = summarize(runs_by_condition[condition])
        pass_rate_pct = None if s["pass_rate"] is None else s["pass_rate"] * 100
        skill_rate_pct = None if s["skill_rate"] is None else s["skill_rate"] * 100
        mcp_rate_pct = None if s["mcp_rate"] is None else s["mcp_rate"] * 100
        print(
            f"| {condition} | {s['n']} | {fmt(pass_rate_pct, 0, suffix='%')} "
            f"| {fmt(s['duration_s'], 1, suffix='s')} | {fmt(s['cost_usd'], 3, prefix='$')} "
            f"| {fmt(s['tokens_in'], 0)} | {fmt(s['tokens_out'], 0)} | {fmt(s['cache_read'], 0)} | {fmt(s['turns'], 1)} "
            f"| {fmt(skill_rate_pct, 0, suffix='%')} | {fmt(mcp_rate_pct, 0, suffix='%')} |"
        )


if __name__ == "__main__":
    main()
