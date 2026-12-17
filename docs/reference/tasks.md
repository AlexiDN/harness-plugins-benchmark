# Task format

## SWE-rebench tasks

Fetched on demand from the public dataset, materialised into `cache/tasks/` (git-ignored), with the base image pulled
when the task runs. Each task has a **clear** and a deliberately **vague** prompt variant. Only the ids are stored in
[calibration files](../guide/calibration.md).

## Hand-made tasks

```
tasks/<tier>/<task-id>/
  task.md       # prompt given to the agent: the only thing it sees
  Dockerfile    # FROM benchmark-base, adds this task's project/
  project/      # starting state of the target project
  tests/        # hidden verification, never shown to the agent
  solution/     # optional good/bad reference diffs, to sanity-check the task
  task.json     # optional: expected_tools, forbidden_tools
```

Scoring: `tests/` is applied to the agent's patch in a **pristine** container, so the agent cannot tamper with it.
Tasks that need the whole app rather than the library under `src/` add an empty `tests/.needs_full_project` marker.

### Tiers

| Tier | Purpose |
|---|---|
| `tasks/small/*` | One isolated bug or stub, scored as a pure library. Fast and cheap. Baseline sanity tier: a capable model often solves them without any plugin. |
| `tasks/refactor/*` | Built to exercise typical refactor-plugin surfaces (structural rename MCP tool, lint Stop hook, test-impact hook). Each has a deliberate trap (aliased import, string reference, file outside the naming convention) so a hand-edit that misses it fails. |
| `tasks/rename-class/` | The original task used to stand up the pipeline. Superseded but kept. |

`tasks/small/config-loader` deliberately baits the mutable-default-argument and over-broad `except Exception`
anti-patterns: a solution written without the plugin's rules reproduces both (see `solution/bad.py`).

## `task.json`

```json
{ "expected_tools": ["mcp__my_plugin"], "forbidden_tools": ["WebSearch"] }
```

Name prefixes. The report adds two columns with the share of runs that called each group. Detection only, nothing is excluded.
