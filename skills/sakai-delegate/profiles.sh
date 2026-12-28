#!/bin/sh
# Read the catalogue in its original layout without requiring a YAML package.
set -eu

case ${XDG_CONFIG_HOME:-} in
    /*) config=$XDG_CONFIG_HOME ;;
    *)  config=$HOME/.config ;;
esac
personal="$config/sakai-delegate/profiles.yaml"
bundled="$(dirname "$0")/profiles.yaml"

if [ "$#" -gt 1 ]; then
    echo "Usage: sh profiles.sh [--init | 'Role Name']" >&2
    exit 2
fi

if [ "${1:-}" = --init ]; then
    umask 077
    mkdir -p "$config/sakai-delegate"
    if [ ! -e "$personal" ] && [ ! -L "$personal" ]; then
        (set -C; cat "$bundled" > "$personal")
    fi
    printf '%s\n' "$personal"
    exit 0
fi

catalogue=$bundled
if [ -e "$personal" ] || [ -L "$personal" ]; then
    catalogue=$personal
fi

if [ "$#" -eq 0 ]; then
    grep -E '^  [^ ]|^    when:' "$catalogue"
else
    awk -v role="$1" '
        /^  [^ ]/ { show = ($0 == "  " role ":") }
        show { print; found = 1 }
        END { if (!found) exit 1 }
    ' "$catalogue"
fi
