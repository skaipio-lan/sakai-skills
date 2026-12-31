#!/usr/bin/env bash
# Run only after the user approves the local server, browser launch and click feedback.
set -eu
umask 077
script_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
exec node "$script_dir/server.cjs" "$@"
