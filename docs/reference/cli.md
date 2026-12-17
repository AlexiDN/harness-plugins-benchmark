# CLI

`./bench <command> [options]`. Every option after the command goes to the underlying script, so
`./bench calibrate --help` shows the real options.

| Command | Runs | Presets |
|---|---|---|
| `calibrate` | `harness/calibrate.py` | |
| `baseline` | `harness/bench.py` | `--calibrated --pool-tag fresh --cleanup-images --baseline-pool-min 15 --n 100000` (all "sometimes" tasks) |
| `run` | `harness/bench.py` | `--calibrated --pool-tag fresh --cleanup-images` |
| `report` | `harness/report.py` | |
| `docker up\|down` | `harness/docker-bench.sh` | needs `sudo` |

## `calibrate`

```bash
./bench calibrate --n 40 --kind feature --runs 3 --target 20 [options]
```

Options are described in [Calibration](../guide/calibration.md).

## `baseline`

```bash
./bench baseline [--n 10] [--baseline-pool-min 15]
```

Runs fresh baselines on the calibrated "sometimes" tasks. Without `--n` it covers all of them: 86 tasks x 15 runs
x 2 prompt versions (clear and vague) is over 2,500 runs, so use `--n` to start smaller.

## `run`

```bash
./bench run --plugin <dir> --n 10 --runs 15 [--model M] [--tasks-parallel T] [--parallel P]
```

## `report`

```bash
./bench report --task <task-id> [--model M] [--plugin NAME[@VERSION]]
```

One row per plugin version. `--plugin` keeps only one plugin, `--model` (default Haiku 5.5) only one model.

## Environment

| Variable | Effect |
|---|---|
| `BENCH_REPORTS_DIR` | Where reports are written and read (default `reports/`). Point it at another repo. |
| `BENCH_DOCKER_DIR`, `BENCH_DOCKER_IMG`, `BENCH_DOCKER_SIZE` | The dedicated daemon, see [Docker and disk](../guide/docker.md). |
| `DOCKER_HOST` | Docker socket used (default: the dedicated daemon). |
| `ANTHROPIC_API_KEY` | API key, instead of an OAuth login. |
