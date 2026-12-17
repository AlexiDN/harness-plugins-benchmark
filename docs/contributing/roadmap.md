# Roadmap

What is being built, what comes next, and what we decided **not** to do. Order within a section is priority.

<span class="status now">now</span> in progress &nbsp;
<span class="status next">next</span> decided, not started &nbsp;
<span class="status later">later</span> if it turns out to be needed &nbsp;
<span class="status no">no</span> decided against

## Now

- <span class="status now">now</span> **Test the CLI for real.** Start the dedicated daemon (`sudo ./bench docker up`), then a small calibration in API mode with `--budget-usd`. The scripts are written but have not been run end to end.
- <span class="status now">now</span> **First real benchmark.** Run the Python dev plugin through `bench run` and write the first report in the reports repo.

## Next

- <span class="status next">next</span> **A cross-task summary.** `report` shows one task at a time. A benchmark covers many, so a table across tasks is the natural next step.
- <span class="status next">next</span> **Calibrate a second model** (Sonnet 5.5), to check that the one-file-per-model flow holds up.

## Later

- <span class="status later">later</span> **Confidence intervals.** Only if differences between baseline and treatment turn out too small to read from the table.
- <span class="status later">later</span> **Other harnesses.** Claude Code only for now. The aim is to support other coding-agent harnesses, which means isolating the Claude-specific parts (`claude -p`, `--plugin-dir`, stream-json parsing) behind a small interface. Not designed yet.
- <span class="status later">later</span> **More sources.** FEA-Bench, and other languages. The source interface is already there.
- <span class="status later">later</span> **Use the never-pass tasks** for future, stronger models. They are indexed in each calibration file.

## Not planned

- <span class="status no">no</span> **A composite score.** One number hides trade-offs. The point is to see every metric side by side.
- <span class="status no">no</span> **Excluding runs** (for example when the plugin was not used). Not using the plugin is a real result.
- <span class="status no">no</span> **Private tasks.** They cannot be reproduced by anyone else.
- <span class="status no">no</span> **Contamination handling.** Baseline and treatment use the same model on "sometimes" tasks, so it cancels out.
- <span class="status no">no</span> **Reports in this repo.** They live in a separate repo.

## Shipped

- <span class="status done">done</span> Per-run containers on a dedicated daemon, stream-json tool-call capture, hidden-test scoring, parallel runs.
- <span class="status done">done</span> SWE-rebench source with clear and vague prompts, gold check of the reference patch.
- <span class="status done">done</span> Per-model calibration with session or API quota handling and a budget limit.
- <span class="status done">done</span> Fresh baselines after selection, pooled per model and task hash.
- <span class="status done">done</span> `./bench` CLI, a report with every metric, a delta row and cache write.
- <span class="status done">done</span> `expected_tools` / `forbidden_tools`, reports in another repo (`BENCH_REPORTS_DIR`), this documentation site.
