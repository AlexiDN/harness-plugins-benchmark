# Benchmark

Harness to measure how much a Claude Code plugin (hooks, skills, MCP tools, …)
actually improves coding-agent performance versus a plain `claude` baseline.

A task is a prompt run against a throwaway copy of a target project. The
agent never sees the test suite that scores it — only the prompt does.

The agentic scoring approach (a real agent doing real work, scored on the
diff it leaves behind against a hidden test suite) is inspired by the
benchmark in [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail).

## Why this benchmark

Other tools already evaluate Claude Code plugins or skills. They answer
different questions from this one, so this is a note on scope, not a ranking.

- **`claude plugin eval`** (built into the CLI) lets a plugin author ship eval
  cases with the plugin and compare against a no-plugin arm. It is a good fit
  for checking that a skill fires when it should and stays quiet when it
  shouldn't. This benchmark instead focuses on whether the code the agent
  writes is *correct*, using hidden test suites inside a container.
- **[eval-bench](https://github.com/derberg/eval-bench)** compares two versions
  of a plugin and scores the output with an LLM judge. This benchmark scores
  with tests the agent never sees, and uses no judge for now.
- **[SkillsBench](https://arxiv.org/abs/2602.12670)** measures how much skills
  help across many domains with a fixed task set. This benchmark targets one
  plugin's language at a time and samples its tasks from existing sources.

What this benchmark aims for:

- Only tools that change the *quality* of the code (skills, hooks, docs-style
  MCPs). Tools that only make a developer's life easier (`gh`, `glab`,
  Playwright) are out of scope.
- Hidden tests, a clear prompt and a deliberately vague one for the same task,
  and no network except the Anthropic API.
- Tasks reused from [SWE-rebench](https://huggingface.co/papers/2505.20411) and
  [FEA-Bench](https://github.com/microsoft/fea-bench) rather than written by
  hand, sampled at random (`n` per source), and filtered to the plugin's
  language so the harness itself stays language-agnostic.

## Task sources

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

## CLI

`./bench calibrate | run | report | docker`: see [docs/cli.md](docs/cli.md).

## Calibration

Only tasks the baseline sometimes solves are useful, and that depends on the model
(committed calibration: Haiku 5.5). See [docs/calibration.md](docs/calibration.md).

## More docs

Docs site: https://alexidn.github.io/benchmark/

[Usage](docs/usage.md) · [Reading a report](docs/reading-a-report.md) · [CLI](docs/cli.md) · [Calibration](docs/calibration.md) · [Notes from real runs](docs/notes.md) · [Plan](docs/plan.md)
