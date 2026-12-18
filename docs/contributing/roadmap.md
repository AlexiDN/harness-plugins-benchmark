# Roadmap

What we do next, in priority order, and what we decided **not** to do.

## Now

- <span class="status now">now</span> **First real benchmarks.** `ponytail` on 10 calibrated tasks with 15 runs each, Haiku 5.5, in three setups: the skill alone, the full plugin without guidance (done), and the full plugin with the default one-line hint (running). 10 tasks proved too few (about ±7.5 points with both prompts): 20 tasks give about ±7 on one prompt, 40 about ±5.
- <span class="status now">now</span> **Cross-task summary.** Done: `report --all` gives one table across tasks, with 95% intervals, and warns under 5 runs.
- <span class="status now">now</span> **Recalibrate on the clear prompt.** Done from the existing runs: 42 "sometimes" tasks. Next, more tasks at 10 runs each to widen the pool.

## Next

- <span class="status next">next</span> **Publish the first report** in the reports repo, with the plugin version and the command used.
- <span class="status next">next</span> **Cost from tokens.** `total_cost_usd` is what Claude Code reports at run time; recompute it from the token counts and a price table so old and new runs compare after a price change.
- <span class="status next">next</span> **Example reports in the repo.** Commit a few real reports so readers see the output without running anything.
- <span class="status next">next</span> **A second model** (Sonnet 5.5): calibrate it and compare.

- <span class="status next">next</span> **Community contributions.** The tool is meant to be participative, so we need a process to design, not just a feature:
    - **Calibrations:** an easy way for people to submit their calibration data (per model), so calibration grows collectively.
    - **Plugin benchmarks:** an easy way to share a benchmark: link to the tested plugin, the result, and the authors' conclusion.
    - **A benchmarks page on the site:** results grouped by plugin (a plugin can have several benchmarks), sortable by number of benchmarks, by success, or by a combination, to find the best plugins.

    Open questions: where the submissions live (reports repo, pull requests?), what metadata is required (plugin version, model, command, seed), and how to keep results comparable.

## Later

- <span class="status later">later</span> **Other harnesses.** Isolate what is Claude Code specific (`claude -p`, `--plugin-dir`, stream-json) behind a small interface.
- <span class="status later">later</span> **More sources.** Other languages, FEA-Bench. Prefer official benchmarks kept out of training data.

## Not planned

- <span class="status no">no</span> **A composite score.** One number hides trade-offs.
- <span class="status no">no</span> **Excluding runs.** Not using the plugin is a real result.
