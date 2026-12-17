---
hide:
  - navigation
  - toc
---

<div class="hero" markdown>

<p class="eyebrow">Harness Plugins Benchmark</p>

# Does your harness plugin actually help?

Run the same task with and without a plugin, score it with tests the agent never sees,
and read **every metric side by side**: a token saving can't hide a quality loss. Supports Claude Code today, other harnesses later.

[Quickstart](getting-started/quickstart.md){ .md-button .md-button--primary }
[How it works](concepts/how-it-works.md){ .md-button }

</div>

<div class="diagram-scroll">
--8<-- "docs/assets/pipeline.svg"
</div>

<div class="grid cards" markdown>

-   **Hidden tests**

    The agent only sees a prompt. A real agent works in a container and is scored on the diff it leaves behind.

-   **Calibrated per model**

    Only tasks the baseline sometimes solves can show an effect. Calibrated once per model, then reused.

-   **Unbiased baselines**

    Baselines are re-run after task selection, so the comparison isn't flattered by the selection itself.

-   **Every metric, always**

    Pass rate, tokens, cost, latency, turns, cache read/write, and a delta row. Nothing is folded into one score.

</div>

## What a report looks like

| condition | runs | pass rate | avg duration | avg cost | avg turns |
|---|---|---|---|---|---|
| baseline | 15 | 40% | 127.1s | $0.215 | 37.7 |
| treatment | 15 | 60% | 113.0s | $0.180 | 31.7 |
| **delta vs baseline** | | **+20 pts** | -11% | -16% | -16% |

*Illustrative numbers.* The full column list is in [Reading a report](guide/reports.md).

## Find your way

<div class="grid cards" markdown>

-   :material-rocket-launch: **Getting started**

    [Install](getting-started/install.md) the prerequisites, then follow the [quickstart](getting-started/quickstart.md).

-   :material-book-open-variant: **How to use**

    [The workflow](guide/workflow.md), [calibration](guide/calibration.md), [running a plugin](guide/running.md), [reading a report](guide/reports.md).

-   :material-cog: **Reference and concepts**

    The [CLI](reference/cli.md), the [task format](reference/tasks.md), and [how it works](concepts/how-it-works.md).

-   :material-source-pull: **Collaborate**

    [Contribute](contributing/index.md), [add a task](contributing/adding-a-task.md), see the [roadmap](contributing/roadmap.md).

</div>
