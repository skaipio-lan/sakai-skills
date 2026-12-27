"""Read one Paseo usage report on stdin and classify it for a model."""
import argparse
import json
import sys
from datetime import datetime, timezone

HOURS = {"weekly": 168, "weekly_model_fable": 168, "five_hour": 5}
PACE = 0.85


def status(report, model, now):
    if not isinstance(report, dict) or report.get("stale") is not False or report.get("status") != "available":
        return "unknown"
    result = "unknown"
    windows = report.get("windows")
    if not isinstance(windows, (list, tuple)):
        return "unknown"
    for window in windows:
        if not isinstance(window, dict) or not isinstance(window.get("id"), str):
            continue
        kind = window.get("id")
        if kind not in HOURS or (kind == "weekly_model_fable" and "fable" not in model.lower()):
            continue
        left = window.get("remainingPct")
        if type(left) not in (int, float) or not 0 <= left <= 100:
            continue
        try:
            reset = datetime.fromisoformat(window["resetsAt"].replace("Z", "+00:00"))
            fraction = (reset - now).total_seconds() / (3600 * HOURS[kind])
        except (KeyError, AttributeError, TypeError, ValueError):
            continue
        if not 0 < fraction <= 1:
            continue
        if left == 0:
            return "exhausted"
        if left < 100 * PACE * fraction:
            result = "conserve"
        elif result == "unknown":
            result = "healthy"
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    args = parser.parse_args()
    print(status(json.load(sys.stdin), args.model, datetime.now(timezone.utc)))
