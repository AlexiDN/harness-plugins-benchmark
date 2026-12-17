# Design principles

Decisions made on purpose. Each one answers a failure mode seen or feared.

<div class="grid cards" markdown>

-   **Public, reproducible tasks only**

    Tasks come from official public benchmarks, ideally ones kept out of training data (SWE-rebench today). They stay
    in their own repos and datasets, not here. No private repos: anyone must be able to rerun a result.

-   **Hidden tests are the score**

    Pass or fail on tests the agent never sees. No LLM judge, no composite score.

-   **Every run counts**

    A plugin the agent ignores is a real result. Runs are never excluded. Plugin usage is shown next to the pass rate.

-   **A neutral instrument**

    Making the agent use the plugin is the plugin's job. The harness observes and reports.

-   **Every metric, side by side**

    Plugins claim different things: fewer tokens, better quality, better cache use, lower latency.
    The report always shows all of them so a gain on one cannot hide a loss on another.

-   **Calibrated, per model**

    Only tasks the baseline sometimes solves can show an effect. A calibration holds for one model.

-   **Unbiased baselines**

    Baselines come from fresh runs taken after task selection, pooled per model and task hash.

-   **Reports live elsewhere**

    This repository is the tool. Results go to a separate reports repo (`BENCH_REPORTS_DIR`).

</div>

!!! note "Contamination"
    SWE-rebench tasks may overlap a model's training data. This is not handled on purpose: tasks are "sometimes" tasks,
    and baseline and treatment use the same model, so the effect cancels out in the comparison.
