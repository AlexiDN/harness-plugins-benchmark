# Quickstart

Start with a small trial to check that everything works, then run a real benchmark.
You need the [install](install.md) done and a plugin in a local folder, here `~/my-plugin`.

## 1. Run a small trial

```bash
./bench run --plugin ~/my-plugin --n 2 --runs 3 --prompt clear
```

This takes 2 tasks and tries each one 3 times without the plugin and 3 times with it: **12 runs** at most.

- `--n`: how many tasks.
- `--runs`: how many attempts per task, without and with the plugin.
- `--prompt clear`: use the original task description only. By default, each task is also run with a deliberately vague
  version, which doubles the number of runs.

!!! warning "Every run costs real tokens and disk"
    Each task downloads an image of 3.5 GB or more, removed once the task is done.
    See [Docker and disk](../guide/docker.md).

## 2. Read the result

The trial prints the id of each task on a line starting with `[sample]`. Use it **in lower case**:

```bash
./bench report --task <task-id>
```

Compare the **baseline** row (without the plugin) with the **treatment** row (with it). Three attempts are enough to
check the setup, not to judge a plugin. [Reading a report](../guide/reports.md) explains each column.

`./bench report --all` shows every task at once.

## 3. Run a real benchmark

```bash
./bench run --plugin ~/my-plugin --n 20 --runs 15 --prompt clear
```

20 tasks x 15 runs x 2 (without and with the plugin) is up to **600 runs**. On one prompt, that measures the pass
rate to about **±7 points** (95 % interval, simulated on the calibrated tasks); 10 tasks give about ±10. Reaching
±5 takes about 40 tasks, or 20 tasks with both prompts (drop `--prompt clear`) when the vague runs are not stuck at 0 %. Runs without the plugin are kept and
reused, so testing a second plugin on the same tasks costs about half.

## Using another model

The tasks above were selected for **Claude Haiku 5.5**. Another model needs its own selection first, which is a long and
costly step: see [Calibration](../guide/calibration.md).
