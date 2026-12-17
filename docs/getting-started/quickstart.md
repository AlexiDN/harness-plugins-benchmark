# Quickstart

Benchmark a plugin on the committed Haiku 5.5 calibration. Three commands after the [install](install.md).

```bash
./bench baseline --n 10          # 1. fresh baseline runs for 10 calibrated tasks (15 runs each)
./bench run --plugin ~/my-plugin --n 10 --runs 15   # 2. the same tasks, with the plugin
./bench report --task <task-id>  # 3. read the result
```

!!! note "`run` tops up baselines by itself"
    `./bench run --plugin` counts the fresh baselines of each drawn task, runs only the missing ones, then runs the
    treatment. Step 1 is optional: it only pre-warms the pool.

!!! warning "Costs real tokens and disk"
    10 tasks x 15 runs x 2 conditions is 300 agent runs, and each task image is 3.5 GB or more.
    Start with `--n 2 --runs 3` to check that everything works.

## Using another model

A calibration only holds for the model it was run with. For a new model, calibrate first:

```bash
./bench calibrate --model claude-sonnet-5-5 --n 40 --kind feature --runs 3 --target 20
```

Details in [Calibration](../guide/calibration.md).
