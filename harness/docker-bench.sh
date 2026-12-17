#!/bin/sh
# Dedicated docker daemon for the benchmark. Images (~3.5 GB each) and containers live in a fixed-size ext4 file,
# loop-mounted on DIR, so they can never fill /var/lib/docker. The host's own docker is not touched.
#   sudo harness/docker-bench.sh up      start (creates the volume the first time)
#   sudo harness/docker-bench.sh down    stop the daemon and unmount
# Override with env: BENCH_DOCKER_DIR (mount point, default /srv/bench-docker), BENCH_DOCKER_IMG
# (volume file, default ~/bench-docker.img of the sudo user), BENCH_DOCKER_SIZE (default 90G; sparse file).
# The harness talks to unix:///run/docker-bench.sock (BENCH_HOST in run.py).
set -eu
dir=${BENCH_DOCKER_DIR:-/srv/bench-docker}
user=${SUDO_USER:-root}
img=${BENCH_DOCKER_IMG:-$(getent passwd "$user" | cut -d: -f6)/bench-docker.img}
size=${BENCH_DOCKER_SIZE:-90G}
sock=/run/docker-bench.sock; pid=/run/docker-bench.pid; cfg=/run/docker-bench.json; log=$dir/dockerd.log
case "${1:-}" in
up)
  [ -S "$sock" ] && { echo "already up"; exit 0; }
  mkdir -p "$dir" /run/docker-bench
  [ -f "$img" ] || { truncate -s "$size" "$img"; mkfs.ext4 -q "$img"; }
  mountpoint -q "$dir" || mount -o loop "$img" "$dir"
  mkdir -p "$dir/data"
  # containerd-namespace: without it this daemon and the host's share containerd and see each other's containers.
  # iptables/bridge off: the shared daemon owns those; the bench network is --internal and goes through the proxy.
  cat > "$cfg" <<JSON
{"hosts": ["unix://$sock"], "data-root": "$dir/data", "exec-root": "/run/docker-bench", "pidfile": "$pid",
 "containerd-namespace": "bench", "containerd-plugins-namespace": "bench-plugins",
 "bridge": "none", "iptables": false, "ip-forward": false}
JSON
  setsid dockerd --config-file "$cfg" >"$log" 2>&1 </dev/null &
  for _ in $(seq 30); do [ -S "$sock" ] && break; sleep 1; done
  [ -S "$sock" ] || { echo "failed, see $log"; exit 1; }
  chown "$user" "$sock"   # the harness runs without sudo
  echo "up: $dir ($size cap), DOCKER_HOST=unix://$sock" ;;
down)
  [ -f "$pid" ] && kill "$(cat "$pid")" && sleep 5
  umount "$dir" 2>/dev/null || true ;;
*) echo "usage: sudo $0 up|down"; exit 2 ;;
esac
