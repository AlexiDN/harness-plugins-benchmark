# Plan

## Goal

Measure whether a Claude Code plugin (skills, hooks, MCP, LSP) helps or hurts, with numbers: same tasks, with and
without the plugin, compared on quality, tokens, cost, latency and cache use. The tool never judges: it reports
every metric next to the others so a gain in one cannot hide a loss in another.

## Principles (decided)

- **Public, reproducible tasks only.** Tasks come from an official benchmark (SWE-rebench), whose tasks are meant to stay
  out of training data, plus the small hand-made tasks in `tasks/`. No private repos. Calibration files list task
  ids only; the content is fetched on demand.
- **Hidden tests are the score.** Pass/fail on tests the agent never sees. No composite score.
- **Calibrated tasks.** Only tasks the baseline sometimes solves can show an effect. A calibration is per model
  (`calibration/<source>.<model>.json`) and must be redone for each new model. The committed one is Haiku 5.5.
- **Every run counts.** A plugin the agent ignores is a real result, so runs are never dropped. The report shows
  how often the plugin was used next to the pass rate.
- **Neutral instrument.** Enforcing tool use is the plugin's job. The harness only observes and reports.
- **Reports live in another repo.** This repo is the tool only.
- **Isolation:** one Docker container per run on a dedicated daemon with a size-capped volume, network limited to
  the Anthropic API through an allowlist proxy. Auth: OAuth credentials mount or API key.
- **Baselines are pooled per model and per task content hash** and reused across plugin iterations.

## Done

- Harness: per-run containers, stream-json tool-call capture, hidden-test scoring, parallel runs, baseline pool.
- SWE-rebench source with clear and vague prompt variants; gold check of the reference patch.
- Calibration with quota handling (session or API mode), budget limit, per-model files and pools.
- `./bench` CLI (`calibrate`, `run`, `report`, `docker`), report with all metrics and a delta vs baseline row.
- Docs split from the README; GitHub Pages from `docs/`.

## Next

1. **Test the new CLI for real:** `./bench docker up`, then a small calibration in API mode with a small budget.
2. ~~Selection bias~~ done: fresh baselines (pool tag `fresh`), topped up by `bench run --plugin` or `bench baseline`.
3. ~~Reports dir~~ done: `BENCH_REPORTS_DIR` env var points at another repo.
4. ~~`expected_tools` / `forbidden_tools`~~ done (optional in `task.json`, report columns, detection only).
5. ~~Metrics by plugin claim~~ done: table in `docs/reading-a-report.md`.
6. **First real benchmark:** the Python dev plugin (lives in `place-du-marche`, not here).
7. **Statistics:** confidence intervals over tasks, only if differences turn out too small to read.
8. ~~README split~~ done.

## Open questions

- SWE-rebench contamination: a `contaminated` calibration file exists; define how tasks get flagged and dropped.
- Which metrics matter for which plugin claims (item 5).
