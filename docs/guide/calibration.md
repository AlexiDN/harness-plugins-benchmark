# Calibration

Most tasks are useless for comparing plugins. A task the baseline always solves leaves no room to improve,
and one it never solves shows nothing either. Calibration keeps the tasks in between.

```bash
./bench calibrate --n 40 --kind feature --runs 10 --tasks-parallel 3 --target 20
```

It runs the baseline `--runs` times per task (about 10: the default), **on the clear prompt only**, and sorts each task by its pass rate.
The vague prompt fails for a reason of its own (information is missing), so it says nothing about how hard the task
is. Benchmarks still run both prompts on the tasks kept.

| Kind | Baseline pass rate | Used by benchmarks? |
|---|---|---|
| **always** | every run passes | No. Nothing left for a plugin to improve. |
| **sometimes** | between 0 and 100 %, e.g. 4 runs out of 12 | **Yes.** The baseline is unstable, so a plugin can visibly raise or lower the rate. |
| **never** | no run passes | No. They stay in the file for future, stronger models. |

A *sometimes* task is one the model can solve but does not solve reliably. Those are the only tasks where a
difference between baseline and plugin can show up. Every one of them is kept, even 1 pass out of 10: calibration
is expensive, and the fresh baselines run later give the real rate. Never-passed tasks only fill up to `--target`.

## The file

`calibration/<source>.<model>.json`, committed to the repo:

```json
{ "model": "claude-haiku-5-5", "keep": ["org__repo-123", "..."], "stats": { "org__repo-123": "4/12" } }
```

`keep` holds task ids, `stats` the baseline passes per task. Only ids are stored: the task content comes from
SWE-rebench (public) and is fetched on demand.

!!! important "A calibration is only valid for the model it was run with"
    The committed one is for **Haiku 5.5**, the cheapest model: `swe-rebench.claude-haiku-5-5.json`.
    `./bench run --model X` reads only the file of X and stops if it is missing.
    A stronger model turns "sometimes" tasks into "always" tasks, so recalibrate for every new model.

## Options that matter

| Option | Effect |
|---|---|
| `--model M` | Model to calibrate with (default `claude-haiku-5-5`). |
| `--quota-mode session` | Subscription. Waits for the 5 h window to reset. Needs the status line quota file, see `harness/quota_statusline.sh`. |
| `--quota-mode api` | Pay per token, never waits. |
| `--budget-usd N` | Stop starting runs once this invocation spent N dollars. Running ones finish. |
| `--tasks-parallel T` / `--parallel P` | Tasks in flight / runs per task. Size T to the machine: each task in flight is 3.5 GB or more of image plus CPU and RAM. |
| `--min-free-gb` | Pause image pulls when the disk is low. |
| `--stop-at HH:MM` | Do not start new runs after this time. |
| `--cleanup-images` | Remove a task's image once it is done. |

Reports are not stored in this repo, which is only the tool.
