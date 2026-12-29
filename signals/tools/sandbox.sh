#!/bin/sh
# sandbox.sh <python of a venv> <script> <arguments>: runs a tool where it sees its own folder and the network, and nothing else of this computer. No keys in its environment.
# Linux with user namespaces. BENCH = the folder of the test, PYDIR = where the Python of the venvs lives.
exec unshare -rm sh -c '
T=$(mktemp -d) && mount -t tmpfs none "$T" && mkdir "$T/py" "$T/b" && mount --bind "$PYDIR" "$T/py" && mount --bind "$BENCH" "$T/b" &&
mount -t tmpfs none /home && mkdir -p "$PYDIR" && mount --bind "$T/py" "$PYDIR" && mount -t tmpfs none /mnt && mkdir -p "$BENCH" && mount --bind "$T/b" "$BENCH" && cd "$BENCH" &&
exec env -i PATH=/usr/bin:/bin HOME="$BENCH/home" TMPDIR="$BENCH/cache" LANG=C.UTF-8 PYTHONPATH="$BENCH/tools" BENCH_GATE="$BENCH_GATE" HF_HUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 "$@"' sh "$@"
