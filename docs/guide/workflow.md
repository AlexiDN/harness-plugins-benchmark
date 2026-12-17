# The workflow

<div class="diagram-scroll">
--8<-- "docs/assets/pipeline.svg"
</div>

| Step | Command | What it does | Cost |
|---|---|---|---|
| 1. calibrate | `./bench calibrate` | Runs the baseline a few times per task and keeps those with a pass rate strictly between 0 and 1. One file per model. | high, once per model |
| 2. baseline | `./bench baseline` | New baseline runs on the kept tasks (15 by default), stored in the `fresh` pool. | medium, shared by every plugin |
| 3. run | `./bench run --plugin <dir>` | Draws calibrated tasks, tops up missing baselines, runs the treatment. | per plugin |
| 4. report | `./bench report --task <id>` | One table per task: every metric for baseline and treatment, plus a delta row. | free |

## Why baselines are re-run after calibration

Calibration keeps a task *because* the baseline failed on some runs. If those same runs served as the baseline,
the baseline would look weaker than it really is and any plugin would look good. The `fresh` pool, made of runs
taken **after** selection, removes that bias. `run` and `report` read only the `fresh` pool once it exists.

## What is shared and what is per plugin

- Calibration files and baseline pools are **per model** and reused by every plugin.
- Only the treatment runs are specific to the plugin under test.
- Baselines are keyed by a hash of the task content: editing a task starts a new pool.
