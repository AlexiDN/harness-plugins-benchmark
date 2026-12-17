# Docker and disk

!!! warning "Task images are heavy"
    A task image holds the whole repository, not just the task: **about 3.5 GB, sometimes 8 GB**. Images are not shared
    between tasks. What takes the space is the code to work on, not the task itself.

Rough estimate for `bench run` with `--tasks-parallel 3` and image cleanup (the default). Not measured: check with `df` on a first run.

| Run | Peak disk |
|---|---|
| 10 tasks | ~10-25 GB |
| 10 tasks without cleanup | ~35-80 GB |
| calibration (hundreds of tasks) | hundreds of GB if not cleaned |

Only the tasks you draw are pulled. `--n 10` pulls 10 images, not the whole calibration.

!!! tip "Not enough room in `/var/lib/docker`? Use the second dockerd"
    Do it for any calibration.

## The dedicated daemon

```bash
sudo ./bench docker up      # start (creates the volume the first time)
sudo ./bench docker down    # stop and unmount
```

A second `dockerd` stores its data in a fixed-size ext4 file loop-mounted elsewhere. Benchmark images and containers
stay there and never touch `/var/lib/docker`. The host's own Docker is not affected. The harness talks to it through
`unix:///run/docker-bench.sock` by default, override with `DOCKER_HOST`.

| Variable | Default |
|---|---|
| `BENCH_DOCKER_DIR` | `/srv/bench-docker` (mount point) |
| `BENCH_DOCKER_IMG` | `~/bench-docker.img` (the volume file, put it on a disk with room) |
| `BENCH_DOCKER_SIZE` | `90G` (sparse, grows as used) |

The daemon uses its own containerd namespace, no bridge and no iptables, so it neither sees nor disturbs the host's containers.
