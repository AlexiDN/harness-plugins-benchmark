#!/usr/bin/env python3
"""Run a benchmark task N times, with and without a plugin, and score it.

Usage:
    python harness/run.py --task tasks/rename-class --plugin <path-to-plugin> --runs 5
    python harness/run.py --task tasks/rename-class --runs 5   # baseline only
"""
import argparse
import datetime
import json
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_IMAGE = "benchmark-base:latest"
CREDENTIALS_PATH = Path.home() / ".claude" / ".credentials.json"


def build_task_image(task_dir: Path) -> str:
    tag = f"benchmark-task-{task_dir.name}:latest"
    subprocess.run(
        ["docker", "build", "-t", tag, "-f", str(task_dir / "Dockerfile"), str(task_dir)],
        check=True,
    )
    return tag


def auth_docker_args() -> list[str]:
    """Pick API-key/env auth if configured, else fall back to mounted OAuth credentials."""
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
        args = []
        for var in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL"):
            if os.environ.get(var):
                args += ["-e", f"{var}={os.environ[var]}"]
        return args
    if CREDENTIALS_PATH.exists():
        return ["-v", f"{CREDENTIALS_PATH}:/home/node/.claude/.credentials.json:ro"]
    raise RuntimeError(
        "No auth available: set ANTHROPIC_API_KEY/ANTHROPIC_AUTH_TOKEN, "
        f"or run `claude login` on the host to populate {CREDENTIALS_PATH}"
    )


def extract_tool_calls(stream_lines: list[str]) -> list[str]:
    """Tool names (in call order) the agent actually invoked, parsed from
    --output-format stream-json. Lets a report distinguish "the plugin's tool
    was available" from "the agent actually called it" -- e.g. whether the
    agent invoked the Skill tool at all, and separately whether it went on to
    call the plugin's MCP tools (mcp__<server>__<tool>), instead of just
    trusting the agent's own prose summary of what it did.
    """
    names = []
    for line in stream_lines:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("type") != "assistant":
            continue
        for block in obj.get("message", {}).get("content", []):
            if block.get("type") == "tool_use" and block.get("name"):
                names.append(block["name"])
    return names


def run_agent(image: str, task_dir: Path, plugin: Path | None, workdir: Path, model: str) -> dict:
    prompt = (task_dir / "task.md").read_text()
    mounts = ["-v", f"{workdir}:/project"]
    extra_args = []
    if plugin is not None:
        mounts += ["-v", f"{plugin.resolve()}:/plugin:ro"]
        extra_args += ["--plugin-dir", "/plugin"]

    cmd = [
        "docker", "run", "--rm",
        "--user", "1000:1000",
        *mounts,
        *auth_docker_args(),
        image,
        "claude", "-p", prompt,
        "--model", model,
        "--output-format", "stream-json",
        "--verbose",
        "--permission-mode", "bypassPermissions",
        # Isolation: exclude the user's globally-enabled plugins/settings so only the
        # explicitly mounted --plugin-dir (if any) affects this run. Without this a
        # baseline run can be silently contaminated by a plugin's SessionStart hook.
        "--setting-sources", "project,local",
        *extra_args,
    ]

    started = datetime.datetime.now(datetime.timezone.utc)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    finished = datetime.datetime.now(datetime.timezone.utc)

    stream_lines = proc.stdout.splitlines()
    result = {
        "started_at": started.isoformat(),
        "duration_s": (finished - started).total_seconds(),
        "returncode": proc.returncode,
        "stderr_tail": proc.stderr[-2000:],
        "tool_calls": extract_tool_calls(stream_lines),
    }
    # stream-json emits one JSON object per line; the final "result" line has
    # the same summary fields (usage, cost, num_turns, result text...) the
    # old single-shot "json" format returned as its only output.
    for line in reversed(stream_lines):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("type") == "result":
            result["agent"] = obj
            break
    else:
        result["agent_raw_stdout"] = proc.stdout[-2000:]
    return result


def score(image: str, task_dir: Path, workdir: Path) -> dict:
    tests_dir = task_dir / "tests"
    if not tests_dir.exists():
        return {"scored": False, "reason": "no tests/ dir"}
    # rename-class-style tasks are a pure library under src/, scored read-only with
    # PYTHONPATH=/project/src. Tasks whose scorer needs to run the whole app (e.g. an
    # E2E test that boots a throwaway postgres via pg_ctl, or imports app.main) need the
    # full project writable and PYTHONPATH=/project instead — signal this per task with
    # an empty marker file `tests/.needs_full_project`.
    needs_full = (tests_dir / ".needs_full_project").exists()
    if needs_full:
        mount_args = ["-v", f"{workdir}:/project"]
        pythonpath = "/project"
        # postgres/initdb (started by conftest.py for E2E scoring) refuses to run as
        # root, and needs a writable $HOME to place its temp cluster.
        user_args = ["--user", "1000:1000", "-e", "HOME=/tmp"]
    else:
        mount_args = ["-v", f"{workdir}/src:/project/src:ro"]
        pythonpath = "/project/src"
        user_args = []
    proc = subprocess.run(
        [
            "docker", "run", "--rm",
            *mount_args,
            *user_args,
            "-v", f"{tests_dir}:/tests:ro",
            "-e", f"PYTHONPATH={pythonpath}",
            "--entrypoint", "python3",
            image,
            "-m", "pytest", "/tests", "-v", "-p", "no:cacheprovider",
        ],
        capture_output=True,
        text=True,
    )
    return {
        "scored": True,
        "passed": proc.returncode == 0,
        "returncode": proc.returncode,
        "output_tail": (proc.stdout + proc.stderr)[-3000:],
    }


def run_once(task_dir: Path, image: str, plugin: Path | None, condition: str, run_idx: int, model: str) -> dict:
    with tempfile.TemporaryDirectory(prefix=f"benchmark-{task_dir.name}-") as tmp:
        workdir = Path(tmp) / "project"
        shutil.copytree(task_dir / "project", workdir)

        agent_result = run_agent(image, task_dir, plugin, workdir, model)
        score_result = score(image, task_dir, workdir)

        report = {
            "run_id": str(uuid.uuid4()),
            "task": task_dir.name,
            "condition": condition,
            "run_index": run_idx,
            **agent_result,
            "score": score_result,
        }

        reports_dir = REPO_ROOT / "reports"
        reports_dir.mkdir(exist_ok=True)
        out_path = reports_dir / f"{task_dir.name}-{condition}-{run_idx}-{report['run_id'][:8]}.json"
        out_path.write_text(json.dumps(report, indent=2))

        usage = agent_result.get("agent", {}).get("usage", {}) or {}
        tokens_in = usage.get("input_tokens")
        tokens_out = usage.get("output_tokens")
        cache_read = usage.get("cache_read_input_tokens")
        cost = agent_result.get("agent", {}).get("total_cost_usd")
        cost_str = f"${cost:.3f}" if isinstance(cost, (int, float)) else "cost=n/a"
        tool_calls = agent_result.get("tool_calls", [])
        skill_used = "Skill" in tool_calls
        mcp_calls = [t for t in tool_calls if t.startswith("mcp__")]
        print(
            f"[{condition} #{run_idx}] passed={score_result.get('passed')} "
            f"tokens_in={tokens_in} tokens_out={tokens_out} cache_read={cache_read} {cost_str} "
            f"skill_used={skill_used} mcp_calls={mcp_calls} "
            f"-> {out_path}"
        )
        return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, type=Path, help="path to tasks/<task-id>")
    ap.add_argument("--plugin", type=Path, default=None, help="path to plugin dir; omit for baseline-only")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--model", default="haiku", help="claude CLI --model value, e.g. haiku, sonnet, opus (default: haiku)")
    ap.add_argument(
        "--skip-baseline", action="store_true",
        help="don't re-run the baseline condition; use when reports/ already has enough "
             "baseline-N runs for this task and you only want more treatment runs (e.g. "
             "after a skill/hook wording change) without re-spending tokens on baseline.",
    )
    args = ap.parse_args()

    if args.skip_baseline and args.plugin is None:
        ap.error("--skip-baseline has nothing to run without --plugin")

    task_dir = args.task.resolve()
    image = build_task_image(task_dir)

    for run_idx in range(args.runs):
        if not args.skip_baseline:
            run_once(task_dir, image, None, "baseline", run_idx, args.model)
        if args.plugin is not None:
            run_once(task_dir, image, args.plugin, "treatment", run_idx, args.model)


if __name__ == "__main__":
    main()
