#!/bin/sh
while kill -0 70110 2>/dev/null; do sleep 5; done
exec python3 -I /private/tmp/claude-501/s/237794622816/scratchpad/lslab/run3.py /private/tmp/claude-501/s/237794622816/scratchpad /private/tmp/claude-501/s/237794622816/scratchpad/bench
