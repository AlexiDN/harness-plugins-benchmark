# CLI

```bash
sudo ./bench docker up           # dedicated docker daemon on a size-capped volume (see below)
./bench calibrate --n 40 --kind feature --runs 3 --target 20 [options]
./bench baseline --runs 15       # fresh, unbiased baselines on every calibrated task (run after calibrate)
./bench run --plugin <dir> --runs 5 [options]   # calibrated tasks only
./bench report --task <task>
```

`calibrate` options worth knowing:
- `--quota-mode session` (default): subscription. Waits for the 5 h window reset (needs the status line
  quota file, see `harness/quota_statusline.sh`) and for the limit message. `--quota-mode api`: pay per token, never waits.
- `--budget-usd N`: stop starting runs once this invocation spent N dollars (running ones finish).
- `--tasks-parallel T` x `--parallel P`: tasks in flight and runs per task. Each task in flight is ~3.5 GB of
  image plus CPU/RAM for its containers: size T to the machine, not to the API limit. `--min-free-gb` pauses pulls when disk is low.
- `--model M`: model to calibrate with (default `claude-haiku-5-5`), stored in the calibration file.
- `--stop-at HH:MM`, `--cleanup-images`.

The harness uses the daemon from `./bench docker up` (`unix:///run/docker-bench.sock`) so images never fill `/var`;
override with `DOCKER_HOST`.

## Why a separate baseline step

Calibration keeps tasks *because* the baseline failed on some runs, so its own runs overstate how hard those tasks are.
`./bench baseline` runs new baselines after the selection (pool `<hash>.fresh`, 15 runs by default, 10-20 is the useful range);
`./bench run` and `report` use only those. Order: `calibrate`, then `baseline`, then `run`.

## Where docker stores its data

`sudo ./bench docker up` starts a second docker daemon (`/run/docker-bench.sock`) whose data lives in a fixed-size ext4
file (default 90G, `~/bench-docker.img`) loop-mounted on `/srv/bench-docker`. Task images and containers
(~3.5 GB per task in flight) stay there and never touch `/var/lib/docker`. The host's own docker is not affected.
Override with `BENCH_DOCKER_DIR`, `BENCH_DOCKER_IMG`, `BENCH_DOCKER_SIZE`. `sudo ./bench docker down` stops and unmounts.

## Disk usage

!!! warning "Task images are heavy"
    A task image holds the whole repository, not just the task: about 3.5 GB, sometimes 8 GB. Images are not shared between tasks.

Rough estimate (not measured, check with `df` on a first run), `bench run` with `--tasks-parallel 3` and image cleanup (the default):

| Run | Peak disk |
|---|---|
| 10 tasks | ~10-25 GB |
| 10 tasks without cleanup | ~35-80 GB |
| calibration (hundreds of tasks) | hundreds of GB if not cleaned |

!!! tip
    If `/var/lib/docker` does not have that much free space, use the second dockerd: `sudo ./bench docker up` (see above). Do it for any calibration.
