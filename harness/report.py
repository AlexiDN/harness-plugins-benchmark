#!/usr/bin/env python3
"""Aggregate reports/*.json for a task into a Markdown summary.

Usage:
    python harness/report.py --task rename-class
    python harness/report.py --task rename-class > reports/rename-class-summary.md
"""
import argparse
import json
import os
import re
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


def delta(t, b, pts=False):
    if t is None or b is None:
        return "n/a"
    if pts:
        return f"{(t - b) * 100:+.0f} pts"
    return f"{(t - b) / b * 100:+.0f}%" if b else "n/a"


def plugin_label(run: dict) -> str:
    p = run.get("plugin")
    if not p:
        return "unknown plugin"  # runs made before the plugin was recorded
    label = f"{p['name']}@{p['version']}" if p.get("version") else p["name"]
    mode = p.get("invocation", "auto")  # runs made before this field relied on automatic triggering
    return {"manual": f"{label} (manual /{p.get('skill')})", "auto": f"{label} (no guidance)"}.get(mode, label)


def ran_on(run: dict, model: str) -> bool:
    """Older runs have no "model" field: use the ids Claude Code reported, without their date suffix.
    With neither (the agent died before its result line) keep the run: failures count."""
    if run.get("model"):
        return run["model"] == model
    used = (run.get("agent") or {}).get("modelUsage") or {}
    return not used or model in used or model in {re.sub(r"-\d{8}$", "", m) for m in used}


def task_tools(task: str) -> dict:
    """Optional expected_tools / forbidden_tools (name prefixes) from the task's task.json. Detection only."""
    for root in (REPO_ROOT / "tasks", REPO_ROOT / "cache" / "tasks"):
        for f in root.glob(f"**/{task}/task.json"):
            return json.loads(f.read_text())
    return {}


def used(runs: list[dict], prefixes: list[str]) -> float | None:
    if not prefixes or not runs:
        return None
    return sum(1 for r in runs if any(t.startswith(tuple(prefixes)) for t in r.get("tool_calls", []))) / len(runs)


def summarize(runs: list[dict], tools: dict | None = None) -> dict:
    tools = tools or {}
    n = len(runs)
    passed = sum(1 for r in runs if r.get("score", {}).get("passed"))
    durations = [r.get("duration_s") for r in runs]
    costs = [r.get("agent", {}).get("total_cost_usd") for r in runs]
    tokens_in = [r.get("agent", {}).get("usage", {}).get("input_tokens") for r in runs]
    tokens_out = [r.get("agent", {}).get("usage", {}).get("output_tokens") for r in runs]
    cache_read = [r.get("agent", {}).get("usage", {}).get("cache_read_input_tokens") for r in runs]
    cache_write = [r.get("agent", {}).get("usage", {}).get("cache_creation_input_tokens") for r in runs]
    turns = [r.get("agent", {}).get("num_turns") for r in runs]
    skill_used = sum(1 for r in runs if "Skill" in r.get("tool_calls", []))
    mcp_used = sum(1 for r in runs if any(t.startswith("mcp__") for t in r.get("tool_calls", [])))
    return {
        "n": n,
        "pass_rate": passed / n if n else None,
        # failed runs that stopped to ask the user something (harness/asked.py); runs never judged count as not asked
        "asked_rate": sum(1 for r in runs if r.get("score", {}).get("asked")) / n if n else None,
        "duration_s": mean_or_none(durations),
        "cost_usd": mean_or_none(costs),
        "tokens_in": mean_or_none(tokens_in),
        "tokens_out": mean_or_none(tokens_out),
        "cache_read": mean_or_none(cache_read),
        "cache_write": mean_or_none(cache_write),
        "turns": mean_or_none(turns),
        "skill_rate": skill_used / n if n else None,
        "mcp_rate": mcp_used / n if n else None,
        "expected_rate": used(runs, tools.get("expected_tools")),
        "forbidden_rate": used(runs, tools.get("forbidden_tools")),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, help="task id, e.g. rename-class")
    ap.add_argument("--model", default="claude-haiku-5-5", help="only runs made with this model (default: claude-haiku-5-5)")
    ap.add_argument("--plugin", help="only this plugin: name or name@version (default: one row per plugin and version)")
    args = ap.parse_args()

    reports_dir = Path(os.environ.get("BENCH_REPORTS_DIR", REPO_ROOT / "reports"))
    runs_by_condition: dict[str, list[dict]] = {}  # "baseline", then one "treatment: <plugin>" per plugin version

    def add(path: Path) -> None:
        run = json.loads(path.read_text())
        if not ran_on(run, args.model):
            return
        condition = run["condition"]
        if condition == "treatment":
            label = plugin_label(run)
            base = label.split(" ")[0]  # drops " (manual /…)": --plugin a@1 keeps every invocation mode
            if args.plugin and args.plugin not in (base, base.split("@")[0]):
                return
            condition = f"treatment: {label}"
        runs_by_condition.setdefault(condition, []).append(run)

    # the condition is part of the pattern: "{task}-*" would also match "{task}--vague-treatment-..."
    for path in sorted(p for c in ("baseline", "treatment") for p in reports_dir.glob(f"{args.task}-{c}-*.json")):
        add(path)
    # baseline-pool/<task>/<hash>/ holds baselines reused across treatment
    # iterations (see --baseline-pool-min in run.py) -- fold every hash's
    # baselines in too, alongside any ad-hoc reports/<task>-baseline-*.json.
    pool_root = reports_dir / "baseline-pool" / args.model / args.task
    if pool_root.exists():
        dirs = [d for d in pool_root.iterdir() if d.is_dir()]
        # runs made after calibration ("fresh") are the unbiased baseline: when they exist, ignore the selection runs
        dirs = [d for d in dirs if d.name.endswith(".fresh")] or dirs
        for path in sorted(p for d in dirs for p in d.glob(f"{args.task}-baseline-*.json")):
            add(path)

    if not runs_by_condition:
        print(f"No reports found for task '{args.task}' in {reports_dir}")
        return
    if args.plugin and not any(c != "baseline" for c in runs_by_condition):
        print(f"WARNING: no runs found for plugin '{args.plugin}'", file=sys.stderr)

    baseline_hashes = {r.get("task_hash") for r in runs_by_condition.get("baseline", []) if r.get("task_hash")}
    treatment_hashes = {r.get("task_hash") for c, runs in runs_by_condition.items() if c != "baseline" for r in runs if r.get("task_hash")}
    if baseline_hashes and treatment_hashes and baseline_hashes != treatment_hashes:
        print(
            f"WARNING: baseline task_hash(es) {baseline_hashes} differ from "
            f"treatment task_hash(es) {treatment_hashes} -- the task content "
            "changed between when these were run, comparison may not be valid.",
            file=sys.stderr,
        )

    print(f"# Benchmark report: {args.task}\n")
    # every run counts: a plugin the agent ignores is a real result. skill/mcp columns show how often it was used.
    rows = dict(sorted(runs_by_condition.items()))
    tools = task_tools(args.task)
    extra = [k for k in ("expected_rate", "forbidden_rate") if tools.get(k.split("_")[0] + "_tools")]
    names = {"expected_rate": "expected tools used", "forbidden_rate": "forbidden tools used"}
    print("| condition | runs | pass rate | asked | avg duration | avg cost | tokens in | tokens out | cache read | cache write | avg turns | skill used | mcp used |" + "".join(f" {names[k]} |" for k in extra))
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|" + "---|" * len(extra))
    sums = {}
    for condition, runs in rows.items():
        s = sums[condition] = summarize(runs, tools)
        pct = lambda v: None if v is None else v * 100
        print(
            f"| {condition} | {s['n']} | {fmt(pct(s['pass_rate']), 0, suffix='%')} | {fmt(pct(s['asked_rate']), 0, suffix='%')} "
            f"| {fmt(s['duration_s'], 1, suffix='s')} | {fmt(s['cost_usd'], 3, prefix='$')} "
            f"| {fmt(s['tokens_in'], 0)} | {fmt(s['tokens_out'], 0)} | {fmt(s['cache_read'], 0)} | {fmt(s['cache_write'], 0)} "
            f"| {fmt(s['turns'], 1)} | {fmt(pct(s['skill_rate']), 0, suffix='%')} | {fmt(pct(s['mcp_rate']), 0, suffix='%')} |"
            + "".join(f" {fmt(pct(s[k]), 0, suffix='%')} |" for k in extra)
        )
    b = sums.get("baseline")
    treatments = [c for c in sums if c != "baseline"]
    for c in treatments if b else []:
        t = sums[c]
        name = "delta vs baseline" + (f": {c.removeprefix('treatment: ')}" if len(treatments) > 1 else "")
        d = lambda k: delta(t[k], b[k])
        print(
            f"| **{name}** | | {delta(t['pass_rate'], b['pass_rate'], pts=True)} | {delta(t['asked_rate'], b['asked_rate'], pts=True)} | {d('duration_s')} | {d('cost_usd')} "
            f"| {d('tokens_in')} | {d('tokens_out')} | {d('cache_read')} | {d('cache_write')} | {d('turns')} | | |" + " |" * len(extra)
        )


if __name__ == "__main__":
    main()
