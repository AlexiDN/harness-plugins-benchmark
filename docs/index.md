---
hide:
  - navigation
  - toc
---

<div class="hero" markdown>

# Does your Claude Code plugin actually help?

Run the same task with and without a plugin, score it with tests the agent never sees,
and read **every metric side by side**: a token saving can't hide a quality loss.

[Get started](usage.md){ .md-button .md-button--primary }
[CLI reference](cli.md){ .md-button }

</div>

```mermaid
flowchart LR
    A[calibrate<br/>pick tasks that sometimes pass] --> B[baseline<br/>fresh runs, no plugin]
    B --> C[run<br/>same tasks, with plugin]
    C --> D[report<br/>all metrics + delta]
```

<div class="grid cards" markdown>

-   **Hidden tests**

    The agent only sees a prompt. A real agent works in a container and is scored on the diff it leaves behind.

-   **Calibrated per model**

    Only tasks the baseline sometimes solves can show an effect. Calibrated once per model, then reused.

-   **Unbiased baselines**

    Baselines are re-run after task selection, so the comparison isn't flattered by the selection itself.

-   **Every metric, always**

    Pass rate, tokens, cost, latency, turns, cache read/write, and a delta row. Nothing is averaged into one score.

</div>

## What a report looks like

| condition | runs | pass rate | avg duration | avg cost | avg turns |
|---|---|---|---|---|---|
| baseline | 15 | 40% | 127.1s | $0.215 | 37.7 |
| treatment | 15 | 60% | 113.0s | $0.180 | 31.7 |
| **delta vs baseline** | | **+20 pts** | -11% | -16% | -16% |

*Illustrative numbers.* See [Reading a report](reading-a-report.md) for the full column list.

## Where to go next

<div class="grid cards" markdown>

-   [**Usage**](usage.md): run a plugin benchmark end to end
-   [**CLI**](cli.md): `calibrate`, `baseline`, `run`, `report`, `docker`
-   [**Calibration**](calibration.md): why and how, one file per model
-   [**Plan**](plan.md): what's done and what's next

</div>
