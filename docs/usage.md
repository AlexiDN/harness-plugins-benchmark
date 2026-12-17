# Usage

```bash
# one-time: build the shared base image
docker build -f Dockerfile.base -t benchmark-base:latest .

# baseline only
python harness/run.py --task tasks/small/safe-path --runs 5

# baseline + treatment with a plugin, non-default model
python harness/run.py \
  --task tasks/refactor/rename-with-tests \
  --plugin <path-to-plugin> \
  --runs 5 \
  --model claude-sonnet-5-5   # default: claude-haiku-5-5

# run several conditions concurrently (each is an independent docker
# container) instead of one at a time -- default is 1 (sequential):
python harness/run.py \
  --task tasks/refactor/rename-with-tests \
  --plugin <path-to-plugin> \
  --runs 5 \
  --parallel 5

# maintain a reusable pool of >=10 baseline runs for this exact task
# content, keyed by a hash of the task dir -- only the missing delta is
# run, so iterating on the plugin (changing the treatment side) never
# re-spends tokens re-running an unchanged baseline. Editing task.md/
# project/tests changes the hash and starts a fresh pool automatically.
python harness/run.py \
  --task tasks/refactor/rename-with-tests \
  --plugin <path-to-plugin> \
  --runs 5 \
  --baseline-pool-min 10

# skip the baseline condition entirely, no pool/hash involved (for when
# you deliberately want treatment-only runs):
python harness/run.py \
  --task tasks/refactor/rename-with-tests \
  --plugin <path-to-plugin> \
  --runs 5 \
  --skip-baseline
```

`--baseline-pool-min N` is the normal way to reuse baselines across plugin
iterations: it stores baseline reports under
`reports/baseline-pool/<task>/<task-content-hash>/` and tops that pool up
to N instead of always producing `--runs` fresh ones. `report.py` reads
both that pool and any ad-hoc `reports/<task>-baseline-*.json` files.

`--skip-baseline` requires `--plugin` (there'd be nothing to run otherwise)
and just omits the baseline condition altogether — no hash check, no pool
interaction, it does not touch existing `reports/<task>-baseline-*.json`
files, and `report.py` still folds those into the comparison table since it
aggregates by filename glob, not by when a report was produced.

Auth: either set `ANTHROPIC_API_KEY` (or `ANTHROPIC_AUTH_TOKEN` +
`ANTHROPIC_BASE_URL`) in the environment, or run `claude login` on the host
first — `run.py` mounts `~/.claude/.credentials.json` into the container as
a fallback.

Each run writes one JSON file to `reports/<task>-<condition>-<run>-<id>.json`
and prints a one-line summary, e.g.:

```
[treatment #0] passed=True tokens_in=85 tokens_out=2182 cache_read=210939 $0.048 skill_used=True mcp_calls=['mcp__plugin_<name>_<server>__<tool>'] -> reports/rename-with-tests-treatment-0-1db7fe8d.json
```

- `skill_used` — whether the agent called the `Skill` tool at all.
- `mcp_calls` — the plugin's MCP tools it actually invoked, in order (empty
  list ≠ the plugin did nothing: a Stop/PostToolUse hook acts without ever
  showing up here — check `passed` and the aggregate report for those).

