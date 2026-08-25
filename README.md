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
tasks/<task-id>/
  task.md       # prompt given to the agent — the only thing it sees
  Dockerfile    # image with the target project + claude CLI baked in
  tests/        # hidden e2e verification, never shown to the agent
  solution/     # optional reference diff, for sanity-checking the task itself

harness/        # orchestration code (Python)
reports/        # run outputs (gitignored, except example)
```

## Status

Bootstrapping. No tasks or harness code yet — see open issues.

## Usage

```
python harness/run.py --task tasks/rename-class --plugin ../place-du-marche/plugins/python-dev --runs 5
```

(not implemented yet)
