# How it works

This page follows one task from start to finish. No command to type, no setup needed.

A **plugin** adds something to Claude Code: instructions, tools, or automatic actions. To know whether it helps, we
compare Claude Code with the plugin to Claude Code without it, on the same work.

## 1. Pick a task

A task is a real project plus a request. An invented example:

> The date library crashes on 29 February. Please fix it.

Claude gets the project and this request. It does not get the tests that will check its work.

Not every task is useful. If Claude always succeeds without the plugin, there is nothing left to improve. If it never
succeeds, there is usually nothing to compare. So we use tasks that Claude solves **sometimes**. Finding them is called
**calibration**, and it is already done for Claude Haiku 5.5.

## 2. Let Claude work, without and with the plugin

Claude solves the task several times without the plugin, then several times with it. Each attempt starts from a clean
copy of the project, so one attempt cannot influence the next.

Why several times? Claude does not give the same answer every time. A single success could be luck.

The rest of the documentation uses these words:

| Word | Meaning |
|---|---|
| **run** | one attempt at a task |
| **baseline** | the runs without the plugin |
| **treatment** | the runs with the plugin |
| **pass rate** | the share of runs that pass the tests |
| **delta** | the difference between treatment and baseline |

## 3. Check the code

When Claude is done, its changes are copied into another clean copy of the project, and the hidden tests run there.
They pass or they fail. Nobody, human or AI, gives a subjective grade.

## 4. Compare

Say the baseline passes 6 runs out of 15 (40%) and the treatment 9 out of 15 (60%). The plugin looks promising on this
task, but a gap this size can still be luck. The same trend on several tasks is much more convincing.

The report also shows cost, time and tokens (the units of text that Claude reads and writes). A plugin that improves the
code but doubles the cost is a trade-off, and you should see it.

## Next

- **Try it:** the [quickstart](../getting-started/quickstart.md) starts with a small trial.
- **Understand the results:** [Reading a report](../guide/reports.md).
- **Look under the hood:** [Architecture](architecture.md) covers containers, network and code layout.
