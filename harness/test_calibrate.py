"""python harness/test_calibrate.py: the quota guard never waits forever on stale status line data."""
import json
import tempfile
import time
from pathlib import Path

import calibrate


def state(rate_limits, age_s):
    with tempfile.TemporaryDirectory() as d:
        calibrate.QUOTA_FILE = Path(d, "quota.json")
        calibrate.QUOTA_FILE.write_text(json.dumps({"captured_at": time.time() - age_s, "rate_limits": rate_limits}))
        calibrate.run.REPORTS_DIR = Path(d)  # no runs yet
        calibrate.MODE, calibrate.BUDGET_USD = "session", None
        return calibrate.quota_state()


def test_stale_quota():
    week = {"seven_day": {"used_percentage": 10, "resets_at": time.time() + 86400}}
    # captured right after a reset, before the window was used: no 5 h block. Runs go on under the run cap.
    assert state(week, 3600) is None
    assert state({"five_hour": {"used_percentage": 99, "resets_at": time.time() + 600}, **week}, 3600).startswith("last known")
    assert state({"five_hour": {"used_percentage": 99, "resets_at": time.time() - 600}, **week}, 3600) is None
    assert state({"five_hour": {"used_percentage": 99, "resets_at": time.time() + 3600}, **week}, 0).startswith("5 h at 99")


if __name__ == "__main__":
    test_stale_quota()
    print("ok")
