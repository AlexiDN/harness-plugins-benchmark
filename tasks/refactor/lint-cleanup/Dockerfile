# Exception to the base image's "no ruff by default" rule (see Dockerfile.base):
# this task exists specifically to exercise the dev-python plugin's ruff-gate.sh
# Stop hook, which fails open (no-ops) when ruff isn't on PATH. A real project that
# wants that hook to do anything brings its own ruff, same as here.
FROM benchmark-base:latest

RUN pip install --break-system-packages --no-cache-dir pytest~=8.4 "ruff~=0.8"

COPY project/ /project/
