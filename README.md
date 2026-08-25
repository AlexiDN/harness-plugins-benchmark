# Benchmark

Harness to measure how much a Claude Code plugin (hooks, skills, LSP, …)
actually improves coding-agent performance versus a plain `claude` baseline.

A task is a prompt run against a throwaway copy of a target project. The
agent never sees the test suite that scores it — only the prompt does.

## How it works

For every task, the harness runs `claude -p "<task prompt>"` twice inside a
fresh Docker container built from the task's project state: once with no
plugin (**baseline**), once with `--plugin-dir <plugin>` (**treatment**).
After each run it executes the task's hidden test suite against the
resulting repo and records pass/fail, tokens, cost, and duration. Repeat N
times per condition, aggregate, compare.

```
Dockerfile.base   # Python + a pinned claude CLI version, shared by every task
tasks/<task-id>/
  task.md       # prompt given to the agent — the only thing it sees
  Dockerfile    # FROM benchmark-base, adds this task's project/ on top
  project/      # the synthetic target project's starting state for this task
  tests/        # hidden e2e verification, never shown to the agent
  solution/     # optional reference diff, for sanity-checking the task itself

harness/        # orchestration code (Python)
reports/        # run outputs (gitignored, except example)
```

Images are built locally on demand (`docker build`), never pushed to a
registry — see `PLAN.md` for why and when that might change.

## Status

Pipeline works end-to-end on one task (`tasks/rename-class`, a mechanical
rename+move): Docker build → agent run → hidden pytest scoring → JSON
report in `reports/`. No plugin exists yet to run as treatment, and no
rollup/aggregation step across multiple runs yet — see `PLAN.md`.

## Usage

```
docker build -f Dockerfile.base -t benchmark-base:latest .
python harness/run.py --task tasks/rename-class --runs 1
python harness/run.py --task tasks/rename-class --plugin ../place-du-marche/plugins/python-dev --runs 5
```
