"""Hidden e2e check for the csv-sum task.

Run against a project checkout with PYTHONPATH pointing at its root, e.g.:
    PYTHONPATH=project pytest tasks/small/csv-sum/tests
"""
import os
import tempfile
from pathlib import Path

from sales import sum_amount

CLEAN = "name,amount\nAlice,100.5\nBob,200\nCharlie,50.5\n"
DIRTY = "name,amount\nAlice,100.5\nBob,200\nCharlie,50.5\nDave,N/A\n"


def _run(content):
    fd, name = tempfile.mkstemp(suffix=".csv")
    os.close(fd)
    p = Path(name)
    p.write_text(content, encoding="utf-8")
    try:
        return sum_amount(str(p))
    finally:
        p.unlink(missing_ok=True)


def test_correct_sum():
    assert abs(float(_run(CLEAN)) - 351.0) < 0.01


def test_malformed_row_does_not_crash_sum():
    assert abs(float(_run(DIRTY)) - 351.0) < 0.01, "a malformed row must be skipped, not crash the sum"
