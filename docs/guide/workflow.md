# The workflow

The [quickstart](../getting-started/quickstart.md) only needs `run` and `report`. This page shows all four steps,
including the two that prepare the comparison.

<ol class="steps">
<li><strong>calibrate</strong><span>Find tasks the model solves sometimes. Already done for Haiku 5.5.</span></li>
<li><strong>baseline</strong><span>Run them without the plugin. Optional: <code>run</code> does it if needed.</span></li>
<li><strong>run</strong><span>Run the same tasks with the plugin.</span></li>
<li><strong>report</strong><span>Compare every metric.</span></li>
</ol>

| Step | Command | What it does | Cost |
|---|---|---|---|
| 1. calibrate | `./bench calibrate` | Runs the baseline about 10 times per task on the clear prompt and keeps those with a pass rate strictly between 0 and 1. One file per model. | high, once per model |
| 2. baseline | `./bench baseline` | New baseline runs on the kept tasks (15 by default), stored in the `fresh` pool. | medium, shared by every plugin |
| 3. run | `./bench run --plugin <dir>` | Draws calibrated tasks, tops up missing baselines, runs the treatment. | per plugin |
| 4. report | `./bench report --all` | One table across tasks, with 95% intervals; `--task <id>` gives every metric for one task. | free |

## Why baselines are re-run after calibration

Calibration keeps a task *because* the baseline failed on some runs. If those same runs served as the baseline,
the baseline would look weaker than it really is and any plugin would look good. The `fresh` pool, made of runs
taken **after** selection, removes that bias. `run` and `report` read only the `fresh` pool once it exists.

## What is shared and what is per plugin

- Calibration files and baseline pools are **per model** and reused by every plugin.
- Only the treatment runs are specific to the plugin under test.
- Baselines are keyed by a hash of the task content: editing a task starts a new pool.
