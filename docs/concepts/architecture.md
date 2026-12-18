# Architecture

The technical side of [How it works](how-it-works.md): what runs where, and what is recorded.

!!! note "Claude Code only, for now"
    The goal is to support other coding-agent harnesses (the programs that run an AI coding agent); see the
    [roadmap](../contributing/roadmap.md).

Each run starts `claude -p "<task prompt>"` in a fresh Docker container built from the task's project state. The
baseline has no plugin, the treatment adds `--plugin-dir <plugin>`.

<div class="diagram-scroll">
--8<-- "docs/assets/architecture.svg"
</div>

## What a run captures

- **Score**: the hidden tests, applied to the agent's patch in a pristine container.
- **Usage**: input/output tokens, cache read and write, cost, number of turns.
- **Latency**: wall-clock duration of the agent run.
- **Tool calls**: parsed from `--output-format stream-json`, which tells "the plugin was available" apart from
  "the agent called it", including `Skill` and `mcp__*` tools.
- **What loaded**: the plugins and skills Claude Code reports at startup. A run warns if the plugin under test or
  the skill to invoke is missing.
- **How the plugin was reached**: a one-line hint (default), a skill invoked by hand, or no guidance at all. See the
  [`run` options](../reference/cli.md#run).
- **Asked**: for a failed run, whether the agent stopped to ask the user a question. A Haiku judge reads its last
  message (`harness/asked.py`).

## Isolation

- One container per run, so runs cannot influence each other.
- The container sits on an internal Docker network. The only way out is an allowlist proxy that reaches the Anthropic API and nothing else.
- The agent never sees the tests: they are mounted only in the scoring container.
- A dedicated Docker daemon keeps the images off the host's Docker (see [Docker and disk](../guide/docker.md)).

## Layout

```
bench               CLI dispatcher
harness/
  run.py            one task: baseline + treatment, N times
  bench.py          many tasks from a source, in parallel
  calibrate.py      pick tasks that sometimes pass (clear prompt)
  report.py         aggregate runs into a table
  asked.py          judge whether a failed run stopped to ask a question
  swe.py            SWE-rebench source
  proxy.py          allowlist proxy
  docker-bench.sh   dedicated docker daemon
calibration/        one file per source and model (committed)
reports/            run outputs (git-ignored, or another repo)
```
