# Plan — Benchmark harness for Claude Code plugins

## Context

Repo: `ai/claude-code/benchmark` on GitLab
(`git@gitlab.autonhomeserver.com:ai/claude-code/benchmark.git`), cloned at
`/home/koby/repos/ai/claude_code/benchmark`, sibling of
`/home/koby/repos/ai/claude_code/place-du-marche` (a Claude Code plugin
marketplace repo — `.claude-plugin/marketplace.json` + `plugins/<name>/`).

## Goal

The user is going to build Claude Code plugins — first one planned is a
**Python dev plugin** (hooks + skills + LSP integration) aimed at making
Claude Code more efficient/cheaper on Python codebases via semantic tooling
(symbol-aware navigation/editing instead of grep+sed, etc.).

There's no existing way to measure whether a plugin like that actually
helps. This repo is a benchmark harness to answer that with numbers:
run the same coding task with and without the plugin, compare success rate,
tokens, cost, and wall-clock time.

Two task shapes, run against a real target codebase:

1. **Simple/mechanical cases** — e.g. rename a class, move a class to
   another module, and update all call sites. Cheap to verify, good for
   catching regressions or basic wins from semantic tooling.
2. **Feature implementation from a prompt** — the agent gets a natural-
   language feature description (like a product/eng ticket) and has to
   implement it in the target repo. It never sees the test suite that will
   grade it — only a human-written prompt.

Scoring in both cases is a **hidden end-to-end test suite**, written by us
ahead of time, never shown to the agent, run after the agent's run
completes to check whether the feature/refactor actually works.

## Prior art (researched, not reused wholesale)

- **[Terminal-Bench](https://github.com/harbor-framework/terminal-bench)**
  (formerly laude-institute/terminal-bench, now under harbor-framework) is
  the closest existing pattern: a benchmark + harness where each task is a
  directory with a `Dockerfile`, a `task.yaml` (the prompt/instructions),
  and a hidden `tests/` suite run after the agent finishes in the
  container. Agent drives a real shell inside Docker. This repo borrows
  that task layout (Dockerfile + prompt + hidden tests) but does **not**
  depend on the terminal-bench codebase — our harness is custom-built
  because we need to swap `--plugin-dir` in/out as the independent
  variable, which nothing off-the-shelf supports.
- **SWE-bench / Multi-SWE-bench** — GitHub-issue-to-patch benchmarks with
  Docker-based hidden test evaluation. Good reference for harness design,
  but built around mining historical PRs from real repos, not around
  authoring our own small tasks iteratively. Not adopted directly.
- No existing framework benchmarks Claude Code plugins/hooks/skills
  specifically, or does baseline-vs-treatment comparison of an agent
  harness's own tooling. This part is genuinely custom.

## Decisions already made

- **Isolation: Docker, one task per container build.** Each task directory
  bakes the target project's starting state + `claude` CLI into an image.
  Reproducible, matches the Terminal-Bench/SWE-bench pattern.
- **Agent driver: `claude` CLI in headless/non-interactive mode**
  (`claude -p "<prompt>"`), not the Agent SDK. Simpler, no extra
  dependency; `--plugin-dir <path>` toggles the independent variable
  between baseline and treatment runs. Use `--output-format json` (or
  equivalent) to capture token usage/cost/turns from the CLI's own
  reporting rather than re-deriving it.
- **Harness language: Python.** Orchestration only (subprocess/Docker
  calls, scoring, reporting) — not the language of the target codebases
  under test, though the first target will likely be a Python project too.
- **Repo layout (created, mostly empty so far):**
  ```
  benchmark/
    README.md
    harness/          # orchestration code — EMPTY, not yet written
    tasks/
      <task-id>/
        task.md        # prompt given to the agent — the only thing it sees
        Dockerfile      # image: target project checkout + claude CLI baked in
        tests/          # hidden e2e verification suite
        solution/       # optional human reference diff, for sanity-checking the task itself
    reports/           # run outputs, gitignored except .gitkeep
  ```
- Initial skeleton commit is already pushed to `main`. No harness code, no
  tasks, no target project chosen yet.

## Open questions / not yet decided

- **Target project for tasks.** None picked yet. Needs to be a real-ish
  Python codebase (existing OSS project, or a small purpose-built one)
  with enough surface area for both mechanical refactors (rename/move
  class + fix call sites) and meaningful feature-sized asks. User said "I
  don't have a project for this yet, but one must exist" — worth checking
  whether to reuse an existing OSS repo (pin a commit) vs. author a small
  synthetic project we fully control. A synthetic project is easier to
  keep task-sized and to avoid hidden-test leakage via the project's own
  existing test suite/docs; a real OSS project is more realistic but noisier.
- **Result aggregation format.** JSON per run in `reports/`, then some
  rollup (CSV? a small script?) — not designed yet.
- **How `--runs N` / repetition and variance reporting works** (LLM output
  is non-deterministic — need enough repeats per condition per task to
  trust a pass-rate delta). Not designed yet.
- **Cost/token accounting source of truth** — confirm `claude -p
  --output-format json` actually reports total cost/tokens per run in a
  way that's stable across CLI versions before building reporting around it.
- **Whether `solution/` (reference diff) is used for anything automated**
  (e.g. sanity check that the hidden tests pass against it) or purely
  documentation for whoever writes the task.

## Next steps (in rough order)

1. Pick or author the target Python project for tasks.
2. Write harness `run.py`: given `--task <dir> --plugin <path|none> --runs N`,
   build the Docker image, run the agent inside it (with/without
   `--plugin-dir`), copy the result out, run `tests/` against it, capture
   pass/fail + tokens + cost + duration, write a JSON report per run.
3. Author the first task end-to-end as a proof of concept — recommend
   starting with a **simple mechanical case** (rename/move a class) since
   it's cheapest to verify and validates the whole pipeline (Docker build →
   agent run → hidden test scoring → report) before investing in
   feature-sized tasks.
4. Add a rollup/report step that aggregates N runs × 2 conditions × task
   into a pass-rate/cost/token comparison.
5. Once the pipeline works end-to-end on one task, author a first
   feature-implementation task (prompt + hidden e2e tests) to validate the
   harder case.
6. Only then: build the actual Python dev plugin (hooks/skills/LSP) in
   `place-du-marche/plugins/`, and run it through this harness as the
   treatment condition against baseline `claude`.
