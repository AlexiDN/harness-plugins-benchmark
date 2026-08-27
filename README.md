# Benchmark

Harness to measure how much a Claude Code plugin (hooks, skills, MCP tools, …)
actually improves coding-agent performance versus a plain `claude` baseline.

A task is a prompt run against a throwaway copy of a target project. The
agent never sees the test suite that scores it — only the prompt does.

## How it works

For every task, the harness runs `claude -p "<task prompt>"` twice inside a
fresh Docker container built from the task's project state: once with no
plugin (**baseline**), once with `--plugin-dir <plugin>` (**treatment**).
Each run captures pass/fail (from the task's hidden test suite), tokens,
cost, duration, and which tools the agent actually called — including
whether it invoked the plugin's `Skill` and any of its MCP tools. Repeat N
times per condition, aggregate, compare.

```
Dockerfile.base   # Python + a pinned claude CLI version, shared by every task
tasks/<tier>/<task-id>/
  task.md       # prompt given to the agent — the only thing it sees
  Dockerfile    # FROM benchmark-base, adds this task's project/ on top
  project/      # the synthetic target project's starting state for this task
  tests/        # hidden e2e verification, never shown to the agent
  solution/     # optional reference good/bad diffs, for sanity-checking the task itself

harness/
  run.py        # runs baseline + treatment, N times, writes reports/*.json
  report.py     # aggregates reports/*.json for one task into a Markdown table
reports/        # run outputs (gitignored)
```

Images are built locally on demand (`docker build`), never pushed to a
registry.

### Task tiers

- `tasks/small/*` — one isolated bug/stub, scored as a pure library
  (`PYTHONPATH=/project/src`, read-only mount). Fast, cheap, no plugin
  surfaces exercised by design — these are the baseline sanity tier.
- `tasks/large/*` — a full FastAPI backend (copy of `claude_code/backend`),
  scored end-to-end against a real Postgres (`tests/.needs_full_project`
  marker, writable mount). Tests a new-feature request in a real codebase.
- `tasks/refactor/*` — purpose-built to exercise the `dev-python` plugin's
  three surfaces (rope MCP refactor tools, the `ruff-gate.sh` Stop hook, the
  `test-impact.sh` PostToolUse hook), each task with a deliberate trap (an
  aliased import, a string-based reference `rope` can't see, a file outside
  the `test_*.py`/`*_test.py` convention the hook greps) so a hand-edit that
  misses the trap is scored as a failure. `move-class-small`/`-large` target
  the MCP tools, `lint-cleanup` targets the ruff hook, `rename-with-tests`
  targets the test-impact hook.
- `tasks/rename-class/` — the original single task used to stand up the
  pipeline; superseded by `tasks/small`/`tasks/refactor` but left in place.

## Usage

```bash
# one-time: build the shared base image
docker build -f Dockerfile.base -t benchmark-base:latest .

# baseline only
python harness/run.py --task tasks/small/safe-path --runs 5

# baseline + treatment with a plugin, non-default model
python harness/run.py \
  --task tasks/refactor/rename-with-tests \
  --plugin ../place-du-marche/plugins/dev-python \
  --runs 5 \
  --model sonnet   # default: haiku
```

Auth: either set `ANTHROPIC_API_KEY` (or `ANTHROPIC_AUTH_TOKEN` +
`ANTHROPIC_BASE_URL`) in the environment, or run `claude login` on the host
first — `run.py` mounts `~/.claude/.credentials.json` into the container as
a fallback.

Each run writes one JSON file to `reports/<task>-<condition>-<run>-<id>.json`
and prints a one-line summary, e.g.:

```
[treatment #0] passed=True tokens_in=85 tokens_out=2182 cache_read=210939 $0.048 skill_used=True mcp_calls=['mcp__plugin_dev-python_rope-refactor__rename_symbol'] -> reports/rename-with-tests-treatment-0-1db7fe8d.json
```

- `skill_used` — whether the agent called the `Skill` tool at all.
- `mcp_calls` — the plugin's MCP tools it actually invoked, in order (empty
  list ≠ the plugin did nothing: a Stop/PostToolUse hook like `ruff-gate.sh`
  or `test-impact.sh` acts without ever showing up here — check `passed` and
  the aggregate report for those).

## Reading a report

```bash
python harness/report.py --task rename-with-tests
```

Prints a Markdown table, one row per condition, averaged across every
`reports/<task>-<condition>-*.json` file present for that task:

| condition | runs | pass rate | avg duration | avg cost | avg tokens in | avg tokens out | avg cache read | avg turns | skill used | mcp used |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 3 | 0% | 127.1s | $0.215 | 302 | 9586 | 1202333 | 37.7 | 0% | 0% |
| treatment | 3 | 33% | 113.0s | $0.180 | 255 | 8741 | 962047 | 31.7 | 0% | 0% |

Read it as: **pass rate** is the headline (did the plugin change whether the
task got done correctly), **cost/tokens/duration** show the efficiency
trade-off, and **skill used / mcp used** show whether the plugin's Skill/MCP
tools were actually invoked by the agent (not just available) — a low rate
here with a high pass-rate delta usually means a hook (not the skill/MCP
path) is doing the work; a low rate with no pass-rate delta means the plugin
mostly went unused on that task.

`report.py` reads every matching file in `reports/`, so delete stale ones
(`rm reports/<task>-*.json`) before a fresh comparison run if you don't want
old runs folded into the average.

## Notes from running this for real

- Small tasks (`tasks/small`) are cheap enough that a capable model often
  hand-edits correctly without ever reaching for the plugin — a
  `skill_used=0%` / `mcp_used=0%` row with equal pass rates on a small task
  is an expected, valid result, not a harness bug.
- Skill/MCP invocation depends heavily on how imperative the `SKILL.md` is.
  An early version of `rope-refactor/SKILL.md` phrased tool use as "default
  to" rather than a hard rule, and on `move-class-large` the MCP tool was
  called in only 1 of 4 treatment runs. Rewriting it as an explicit "call
  this tool, don't hand-edit, even if it looks faster" rule (plus an
  ordering rule for multi-symbol moves) brought MCP usage to 5/5 and pass
  rate to 80% (vs baseline 40%) over 5 fresh runs. Use `--runs` ≥ 3-5 before
  trusting a rate; a single run proves nothing either way, and skill wording
  changes are worth re-validating with a real run, not just re-reading the
  prose.
- rope can silently miss a reference it doesn't recognize — e.g. an aliased
  import (`from x.models import Foo as F`) keeps working under the old
  module path/name after a move/rename, and `changed_files` won't mention
  the file at all. `move-class-small`'s deliberate alias trap dropped
  treatment pass rate to 40% (vs baseline 100%) until the skill was given an
  explicit "grep the old name project-wide afterward" step, which brought it
  to 80%. The residual 20% is the agent claiming to have verified without
  actually running the grep — an instruction-following limit of the model
  (Haiku here), not a gap in the skill's content.
