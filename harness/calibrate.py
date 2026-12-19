#!/usr/bin/env python3
"""Pick the tasks worth benchmarking: run the baseline a few times, keep the ones it doesn't always solve.

    python harness/calibrate.py --n 40 --kind feature --runs 10 --tasks-parallel 3 --cleanup-images --target 20

Runs baseline-only into the baseline pool (reports/baseline-pool/...), so these runs are not wasted: a later
plugin run on the same task reuses them. Measured on the clear prompt only: the vague one fails for reasons of its
own (missing information), and pooling both made "sometimes" tasks out of 15/15 clear + 0/15 vague. Per task:
  - pass rate 0 < r < 1   -> keep
  - r == 1 (always passes)-> never kept: no room to show an improvement
  - r == 0 (never passes) -> only used to fill up to --target when there aren't enough "sometimes" tasks
Writes calibration/<source>.<model>.json; bench.py --calibrated then draws from "keep".
"""
import datetime
import json
import os
import re
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path

import bench
import run

# Quota guard. quota.json is written by harness/quota_statusline.sh from the interactive session's status line,
# so an interactive Claude Code session must stay open during the batch.
QUOTA_FILE = Path(os.environ.get("BENCH_QUOTA_FILE") or Path.home() / ".cache/benchmark/quota.json")
STOP_PCT = 98.0      # stop starting runs above this share of the 5 h window
MAX_AGE_S = 180      # quota data older than this is not trusted
MIN_LEFT_S = 300     # don't start runs when the window resets in less than this
RUNS_PER_WINDOW = 1200 # baseline runs per 5 h window, used only when the live quota data is stale
LIMIT_TEXT = "hit your"  # text Claude prints when the account limit is reached
# The status line can show less than the real limit (it lags), so a limit error is the authority: no run starts
# until the reset it names ("You've hit your 5-hour limit · resets 5:30pm (UTC)").
blocked_until = 0.0
RESET_RE = re.compile(r"resets (\d{1,2})(?::(\d{2}))?(am|pm) \(UTC\)")
halt = threading.Event()
# set by main(): "session" waits for the subscription's 5 h resets, "api" never waits (pay per token)
MODE, BUDGET_USD, STARTED = "session", None, time.time()


def reset_epoch(text: str) -> float:
    """Epoch of the reset named in a limit message; 30 min later when the text has no usable time."""
    m = RESET_RE.search(text)
    if not m:
        return time.time() + 1800
    h, mi = int(m[1]) % 12 + (12 if m[3] == "pm" else 0), int(m[2] or 0)
    now = datetime.datetime.now(datetime.timezone.utc)
    at = now.replace(hour=h, minute=mi, second=0, microsecond=0)
    if at <= now:
        at += datetime.timedelta(days=1)
    return at.timestamp() + 60


def window_runs(start: float) -> int:
    """Baseline runs written since `start` (a 5 h window's start)."""
    return sum(1 for f in (run.REPORTS_DIR / "baseline-pool").rglob("*.json") if f.stat().st_mtime >= start)


def spent_usd(since: float) -> float:
    """Cost of the baseline runs written since `since`."""
    total = 0.0
    for f in (run.REPORTS_DIR / "baseline-pool").rglob("*.json"):
        if f.stat().st_mtime >= since:
            total += ((json.loads(f.read_text(errors="ignore") or "{}").get("agent") or {}).get("total_cost_usd")) or 0
    return total


def quota_state():
    """None when a run may start, otherwise why not. Strings starting with 'STOP' are final (no waiting)."""
    if BUDGET_USD is not None and (spent := spent_usd(STARTED)) >= BUDGET_USD:
        return f"STOP budget reached (${spent:.2f} of ${BUDGET_USD:.2f})"
    if MODE == "api":
        return None
    if time.time() < blocked_until:
        return f"account limit hit, waiting for the reset at {datetime.datetime.fromtimestamp(blocked_until):%H:%M}"
    try:
        q = json.loads(QUOTA_FILE.read_text())
    except (OSError, ValueError):
        return "no quota file (is an interactive Claude Code session open?)"
    now = time.time()
    rl = q.get("rate_limits") or {}
    fh = rl.get("five_hour")
    week = rl.get("seven_day") or {}
    fresh = now - q.get("captured_at", 0) <= MAX_AGE_S
    if not fresh:
        # session closed: no live percentage. The last known value still applies while its window is open.
        reset = (fh or {}).get("resets_at")
        if reset is not None and reset > now and (fh.get("used_percentage") or 0) >= STOP_PCT:
            return f"last known 5 h at {fh['used_percentage']}% (limit {STOP_PCT}%), window open until reset"
        # otherwise keep going under the per-window run cap only
        if reset is None:
            # no 5 h block: Claude Code omits it while the window is unused, so the window began after the capture
            start = max(q.get("captured_at", 0), now - 5 * 3600)
        else:
            while reset <= now:
                reset += 5 * 3600
            start = reset - 5 * 3600
        used = window_runs(start)
        if used >= RUNS_PER_WINDOW:
            return f"no live quota data, {used} runs in this 5 h window (cap {RUNS_PER_WINDOW})"
        return None
    if fh is None:
        pct = 0  # fresh status line without a 5 h block: Claude Code omits it while the window is unused (after a reset)
    else:
        pct, reset = fh.get("used_percentage"), fh.get("resets_at")
        if pct is None or reset is None:
            return "no 5 h quota in the status line data"
        if reset - now < MIN_LEFT_S:
            return "5 h window resets in less than 5 min"
    if pct >= STOP_PCT:
        return f"5 h at {pct}% (limit {STOP_PCT}%)"
    if (week.get("used_percentage") or 0) >= STOP_PCT:
        return f"7 d at {week['used_percentage']}% (limit {STOP_PCT}%)"
    return None


def wait_for_quota(stop_at) -> bool:
    """Wait for quota to be available; False when --stop-at is reached first."""
    last = None
    while True:
        reason = quota_state()
        if reason is None:
            return True
        if reason.startswith("STOP"):
            print(f"[quota] {reason}, no new tasks", flush=True)
            return False
        if stop_at and datetime.datetime.now() >= stop_at:
            return False
        if reason != last:
            print(f"[quota] waiting: {reason}", flush=True)
            last = reason
        time.sleep(60)


def limit_reached_since(since: float) -> str | None:
    """A report written since `since` that is an error saying the account limit was hit is set aside, not counted.
    Matches the agent's error result only: a successful run may quote the phrase in its answer.
    Returns the limit message, or None."""
    hit = None
    for f in (run.REPORTS_DIR).rglob("*.json"):
        if f.stat().st_mtime < since:
            continue
        r = json.loads(f.read_text(errors="ignore") or "{}")
        agent = r.get("agent") or {}
        if agent.get("is_error") and LIMIT_TEXT in str(agent.get("result", "")):
            f.rename(f.with_suffix(".json.limit-hit"))
            hit = str(agent["result"])
    return hit


def pass_counts(task_dir, model) -> tuple[int, int]:
    pool = run.REPORTS_DIR / "baseline-pool" / model / task_dir.name / run.hash_task_dir(task_dir)
    reports = [json.loads(f.read_text()) for f in pool.glob(f"{task_dir.name}-baseline-*.json")]
    # a run that never got an answer from the API (expired auth, outage) says nothing about the task;
    # a run killed by --run-timeout does: the agent was stuck, count it as a failure
    reports = [r for r in reports if r.get("timed_out") or (r.get("agent") and not r["agent"].get("is_error"))]
    return sum(bool(r["score"].get("passed")) for r in reports), len(reports)


def main():
    ap = run.build_parser()
    bench.add_bench_args(ap)
    ap.add_argument("--target", type=int, default=20, help="tasks to keep; 'never passes' tasks fill the gap (default: 20)")
    ap.add_argument("--quota-mode", choices=["session", "api"], default="session",
                    help="session: subscription, wait for the 5 h window resets (needs the status line quota file). "
                         "api: API key / token billing, never wait (default: session)")
    ap.add_argument("--budget-usd", type=float, default=None,
                    help="stop starting runs once this much was spent by this invocation (running ones finish)")
    ap.set_defaults(plugin=None, baseline_pool_min=None, prompt="clear", runs=10)
    args = ap.parse_args()
    args.baseline_pool_min = args.runs  # baseline goes to the pool
    args.calibrated = False
    global MODE, BUDGET_USD, STARTED
    MODE, BUDGET_USD, STARTED = args.quota_mode, args.budget_usd, time.time()
    sources = bench.pick_sources(ap, args)

    allowed = None
    if args.network == "isolated":
        allowed = ["api.anthropic.com", *args.allow_host]
        run.ensure_proxy(allowed)

    import concurrent.futures
    import threading
    write_lock = threading.Lock()
    for name in sources:
        src = bench.SOURCES[name]
        # never re-measure a task that already has baseline runs or a calibration result
        # a task whose runs were all set aside at the account limit (*.json.limit-hit only) was not tested: keep it in the pool
        pool_dir = run.REPORTS_DIR / "baseline-pool" / args.model
        pool_dir.mkdir(parents=True, exist_ok=True)
        tested = {d.name.removesuffix("--vague") for d in pool_dir.iterdir()
                  if d.is_dir() and any(d.rglob("*.json"))}
        for f in bench.CALIBRATION.glob("*.json"):
            data = json.loads(f.read_text())
            if data.get("model") not in (None, args.model):
                continue  # tested with another model: says nothing about this one
            # gold file: tasks whose reference check failed (dropped for good). A passing one is tested only once it has runs
            # (above), so one set aside at the limit comes back.
            tested |= {i for i, v in data.items() if not v.get("ok")} if f.name.endswith("-gold.json") else set(data.get("stats", {}))
        pool = [i for i in src.ids(args.kind) if i not in tested]
        print(f"[{name}] {len(tested)} already tested, {len(pool)} candidates", flush=True)
        rows = src.sample(args.n, args.seed, args.kind, pool)
        out = bench.calibration_file(name, args.model)
        out.parent.mkdir(exist_ok=True)
        gold_f = bench.CALIBRATION / f"{name}-gold.json"
        stats, dropped = {}, []

        def one(row):
            """One task end to end, then its result goes to disk at once: a crash or kill loses nothing."""
            if halt.is_set():
                return
            if not wait_for_quota(args.stop_at):
                halt.set()  # --stop-at reached or budget spent
                return
            since = time.time()
            bench.run_instance(args, name, row, allowed)
            message = limit_reached_since(since)
            if message:
                # set aside (retried later: its task has no counted run); no new run until the named reset
                global blocked_until
                blocked_until = reset_epoch(message)
                print(f"[quota] account limit hit during {row['instance_id']}: run set aside, waiting for reset "
                      f"({datetime.datetime.fromtimestamp(blocked_until):%H:%M})", flush=True)
                return
            iid = row["instance_id"]
            gold = json.loads(gold_f.read_text()) if gold_f.exists() else {}
            with write_lock:
                if not gold.get(iid, {}).get("ok"):
                    dropped.append(iid)
                    print(f"[{name}] {iid}: dropped, reference patch does not pass here", flush=True)
                    return
                p, t = pass_counts(src.materialize(row, "clear"), args.model)
                stats[iid] = [p, t]
                done = json.loads(out.read_text()) if out.exists() else {"keep": [], "stats": {}}
                sometimes = [i for i, (a, b) in stats.items() if b and 0 < a < b]
                never = [i for i, (a, b) in stats.items() if b and a == 0]
                keep = sometimes + never[: max(0, args.target - len(sometimes))]
                out.write_text(json.dumps({
                    "model": args.model,
                    "keep": sorted(set(done["keep"]) | set(keep)),
                    "stats": {**done["stats"], **{i: f"{a}/{b}" for i, (a, b) in stats.items()}},
                }, indent=1))

        def safe(row):
            try:
                one(row)
            except Exception as exc:  # one broken task must not end a 7 h run
                print(f"[{name}] {row['instance_id']}: failed ({type(exc).__name__}: {exc})", file=sys.stderr, flush=True)

        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.tasks_parallel)) as ex:
            list(ex.map(safe, rows))
        sometimes = [i for i, (p, t) in stats.items() if t and 0 < p < t]
        never = [i for i, (p, t) in stats.items() if t and p == 0]
        print(f"[{name}] sampled={len(rows)} dropped(gold fails/unbuildable)={len(dropped)} measured={len(stats)} "
              f"sometimes={len(sometimes)} never={len(never)} always={sum(1 for p, t in stats.values() if t and p == t)} "
              f"-> kept {len(json.loads(out.read_text())['keep']) if out.exists() else 0}", flush=True)


if __name__ == "__main__":
    main()
