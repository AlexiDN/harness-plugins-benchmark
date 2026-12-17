---
hide:
  - navigation
  - toc
---

<div class="hero" markdown>

<p class="eyebrow">Harness Plugins Benchmark</p>

# Does your Claude Code plugin actually help?

Plugins promise better code, lower cost or faster answers. This tool checks: it gives Claude Code the same coding
tasks **with and without** your plugin, and compares the results.

[See how it works](concepts/how-it-works.md){ .md-button .md-button--primary }
[Try it](getting-started/quickstart.md){ .md-button }

</div>

<ol class="steps">
<li><strong>Same task, two ways</strong><span>Claude Code works on it several times without the plugin, then several times with it.</span></li>
<li><strong>Check the code</strong><span>Automated tests, which Claude never sees, say whether each attempt works.</span></li>
<li><strong>Compare</strong><span>Success, cost and speed, side by side.</span></li>
</ol>

## What you get

| | attempts | success rate | average time | average cost |
|---|---|---|---|---|
| without plugin | 15 | 40% | 127s | $0.215 |
| with plugin | 15 | 60% | 113s | $0.180 |
| **difference** | | **+20 points** | **-11%** | **-16%** |

**How to read it:** with the plugin, Claude solved this task in 60% of its attempts instead of 40%, and each attempt
cost 16% less. One task is only a hint: look for the same trend across several tasks.

*Illustrative numbers, not a real plugin.*

## Why trust the result

<div class="grid cards" markdown>

-   **The tests stay hidden**

    Claude only gets the request, as it would from you. It cannot write code just to please the tests.

-   **Every attempt counts**

    Claude does not succeed every time, so each task is repeated. No attempt is thrown away.

-   **Nothing is hidden in a single score**

    You see success, cost and time together, so a saving cannot hide a drop in quality.

-   **Anyone can rerun it**

    The tasks come from a public collection of real issues in open-source projects.

</div>

## Where to go next

<div class="grid cards" markdown>

-   :material-lightbulb-on-outline: **I want to understand**

    [How it works](concepts/how-it-works.md) follows one task from start to finish, without any command.

-   :material-rocket-launch: **I want to test my plugin**

    [Install](getting-started/install.md), then run a small trial with the [quickstart](getting-started/quickstart.md).

-   :material-cog: **I want the details**

    [The full workflow](guide/workflow.md), the [architecture](concepts/architecture.md) and the [CLI](reference/cli.md).

-   :material-source-pull: **I want to help**

    [Contribute](contributing/index.md) or see the [roadmap](contributing/roadmap.md).

</div>
