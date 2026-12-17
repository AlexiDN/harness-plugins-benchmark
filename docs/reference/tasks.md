# Task format

Tasks are not stored in this repo. SWE-rebench tasks are fetched from the public dataset. Any other task lives in its own
repo and is passed with `--task <path>`, in the directory format below.

## SWE-rebench tasks

Fetched on demand from the public dataset, materialised into `cache/tasks/` (git-ignored), with the base image pulled
when the task runs. Each task has a **clear** and a deliberately **vague** prompt variant. Only the ids are stored in
[calibration files](../guide/calibration.md).

## Task directory

```
<task-id>/
  task.md       # prompt given to the agent: the only thing it sees
  Dockerfile    # FROM benchmark-base, adds this task's project/
  project/      # starting state of the target project
  tests/        # hidden verification, never shown to the agent
  task.json     # optional: expected_tools, forbidden_tools
```

Scoring: `tests/` is applied to the agent's patch in a **pristine** container, so the agent cannot tamper with it.
Tasks that need the whole app rather than the library under `src/` add an empty `tests/.needs_full_project` marker.

## `task.json`

```json
{ "expected_tools": ["mcp__my_plugin"], "forbidden_tools": ["WebSearch"] }
```

Name prefixes. The report adds two columns with the share of runs that called each group. Detection only, nothing is excluded.
