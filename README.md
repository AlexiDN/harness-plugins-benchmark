# Benchmark

Harness to measure how much a Claude Code plugin (hooks, skills, MCP tools, …)
actually improves coding-agent performance versus a plain `claude` baseline.

A task is a prompt run against a throwaway copy of a target project. The
agent never sees the test suite that scores it — only the prompt does.

The agentic scoring approach (a real agent doing real work, scored on the
diff it leaves behind against a hidden test suite) is inspired by the
benchmark in [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail).

Task sources:
- `tasks/large/*` uses a private FastAPI backend (not public), itself an
  extract of [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template).
- `tasks/rename-class/` is adapted from
  [AlexiDN/openstoreplugin](https://github.com/AlexiDN/openstoreplugin), another of my repos.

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
  (`PYTHONPATH=/project/src`, read-only mount). Fast, cheap, and generally no
  plugin surface exercised by design — these are the baseline sanity tier.
  Exception: `tasks/small/config-loader` deliberately baits the mutable
  default argument and overly-broad `except Exception` anti-patterns
  `dev-python`'s `python-idioms` skill covers — a solution written without
  the skill's rules in mind reproduces both by default (see
  `solution/bad.py`) and fails 2 of the 5 hidden tests.
- `tasks/large/*` — a full FastAPI backend (copy of `claude_code/backend`),
  scored end-to-end against a real Postgres (`tests/.needs_full_project`
  marker, writable mount). Tests a new-feature request in a real codebase.
- `tasks/refactor/*` — purpose-built to exercise plugin surfaces commonly
  found in refactor-assistance plugins (a structural rename/move MCP tool, a
  post-edit lint Stop hook, a test-impact-hint PostToolUse hook), each task
  with a deliberate trap (an aliased import, a string-based reference a
  structural tool can't see, a file outside the naming convention a
  grep-based hook scans) so a hand-edit that misses the trap is scored as a
  failure. `move-class-small`/`-large` target a structural refactor tool,
  `lint-cleanup` targets a lint hook, `rename-with-tests` targets a
  test-impact hook.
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
  --plugin <path-to-plugin> \
  --runs 5 \
  --model sonnet   # default: haiku

# run several conditions concurrently (each is an independent docker
# container) instead of one at a time -- default is 1 (sequential):
python harness/run.py \
  --task tasks/refactor/rename-with-tests \
  --plugin <path-to-plugin> \
  --runs 5 \
  --parallel 5

# maintain a reusable pool of >=10 baseline runs for this exact task
# content, keyed by a hash of the task dir -- only the missing delta is
# run, so iterating on the plugin (changing the treatment side) never
# re-spends tokens re-running an unchanged baseline. Editing task.md/
# project/tests changes the hash and starts a fresh pool automatically.
python harness/run.py \
  --task tasks/refactor/rename-with-tests \
  --plugin <path-to-plugin> \
  --runs 5 \
  --baseline-pool-min 10

# skip the baseline condition entirely, no pool/hash involved (for when
# you deliberately want treatment-only runs):
python harness/run.py \
  --task tasks/refactor/rename-with-tests \
  --plugin <path-to-plugin> \
  --runs 5 \
  --skip-baseline
```

`--baseline-pool-min N` is the normal way to reuse baselines across plugin
iterations: it stores baseline reports under
`reports/baseline-pool/<task>/<task-content-hash>/` and tops that pool up
to N instead of always producing `--runs` fresh ones. `report.py` reads
both that pool and any ad-hoc `reports/<task>-baseline-*.json` files.

`--skip-baseline` requires `--plugin` (there'd be nothing to run otherwise)
and just omits the baseline condition altogether — no hash check, no pool
interaction, it does not touch existing `reports/<task>-baseline-*.json`
files, and `report.py` still folds those into the comparison table since it
aggregates by filename glob, not by when a report was produced.

Auth: either set `ANTHROPIC_API_KEY` (or `ANTHROPIC_AUTH_TOKEN` +
`ANTHROPIC_BASE_URL`) in the environment, or run `claude login` on the host
first — `run.py` mounts `~/.claude/.credentials.json` into the container as
a fallback.

Each run writes one JSON file to `reports/<task>-<condition>-<run>-<id>.json`
and prints a one-line summary, e.g.:

```
[treatment #0] passed=True tokens_in=85 tokens_out=2182 cache_read=210939 $0.048 skill_used=True mcp_calls=['mcp__plugin_<name>_<server>__<tool>'] -> reports/rename-with-tests-treatment-0-1db7fe8d.json
```

- `skill_used` — whether the agent called the `Skill` tool at all.
- `mcp_calls` — the plugin's MCP tools it actually invoked, in order (empty
  list ≠ the plugin did nothing: a Stop/PostToolUse hook acts without ever
  showing up here — check `passed` and the aggregate report for those).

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
- Skill/MCP invocation depends heavily on how imperative the plugin's
  `SKILL.md` is. A skill that phrases tool use as "default to" rather than a
  hard rule sees much lower MCP usage on multi-symbol moves (observed as low
  as 1 of 4 treatment runs) than one that states an explicit "call this
  tool, don't hand-edit, even if it looks faster" rule (plus an ordering
  rule for multi-symbol moves), which brought MCP usage to 5/5 and pass rate
  up by 40 points over 5 fresh runs in one comparison. Use `--runs` ≥ 3-5
  before trusting a rate; a single run proves nothing either way, and skill
  wording changes are worth re-validating with a real run, not just
  re-reading the prose.
- A structural refactor tool can silently miss a reference it doesn't
  recognize — e.g. an aliased import (`from x.models import Foo as F`)
  keeps working under the old module path/name after a move/rename, and
  `changed_files` won't mention the file at all. `move-class-small`'s
  deliberate alias trap dropped treatment pass rate well below baseline
  until the skill was given an explicit "grep the old name project-wide
  afterward" step, which recovered most of the gap. A residual failure rate
  where the agent claims to have verified without actually running the grep
  reflects an instruction-following limit of the model, not a gap in the
  skill's content.
