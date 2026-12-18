# Running a plugin

## On calibrated tasks (the normal way)

```bash
./bench run --plugin ~/my-plugin --n 20 --runs 15
```

`--n` tasks are drawn from the "sometimes" tasks of the model's calibration. 20 tasks x 15 runs measure the pass
rate to about ±7 points on one prompt, 40 tasks to about ±5. More tasks narrow that faster than more runs per task. Missing fresh baselines are run first,
then the treatment. Options go through to `harness/bench.py`, see [CLI](../reference/cli.md).

## On a single task

`harness/run.py` runs one task directory, for tasks kept in your own repo:

```bash
# baseline only
python harness/run.py --task <path-to-task> --runs 5

# baseline + treatment
python harness/run.py --task <path-to-task> --plugin ~/my-plugin --runs 5

# conditions in parallel (default 1)
python harness/run.py --task <path-to-task> --plugin ~/my-plugin --runs 5 --parallel 5

# reuse a baseline pool of at least 10 runs, run only the missing ones
python harness/run.py --task <path-to-task> --plugin ~/my-plugin --runs 5 --baseline-pool-min 10

# treatment only
python harness/run.py --task <path-to-task> --plugin ~/my-plugin --runs 5 --skip-baseline
```

??? info "Baseline pool details"
    `--baseline-pool-min N` stores baselines under `reports/baseline-pool/<model>/<task>/<task-content-hash>/`
    and tops the pool up to N instead of making `--runs` new ones. Editing `task.md`, `project/` or `tests/` changes
    the hash and starts a new pool. `--skip-baseline` needs `--plugin`, touches no pool, and `report` still folds in
    existing baseline files.

## What a run prints

```
[treatment #0] passed=True tokens_in=85 tokens_out=2182 cache_read=210939 $0.048 skill_used=True mcp_calls=['mcp__plugin_x__y'] -> reports/....json
```

- `skill_used`: whether the agent called the `Skill` tool at all.
- `mcp_calls`: the plugin's MCP tools it invoked, in order. An empty list does not mean the plugin did nothing:
  a hook acts without showing up here.

One JSON file per run goes to `reports/` (or `$BENCH_REPORTS_DIR`).
