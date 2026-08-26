import os
import sys
import json


def load_records(path):
    with open(path) as f:
        return json.load(f)


def audit_status(records):
    result = flag_suspicious(records)
    return len(records)


def flag_suspicious(records):
    return [r for r in records if r.get("qty", 0) < 0]


def total_active(records):
    return sum(r["qty"] for r in records if r.get("status") == "active")
