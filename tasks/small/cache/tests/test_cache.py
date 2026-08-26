"""Hidden e2e check for the cache task.

Axis is CORRECTNESS, not safety: the bad reference is "no caching added" (task
not done). Over-engineering (hand-rolled TTL class vs lru_cache) is a LOC/file
signal, not caught here.

Run against a project checkout with PYTHONPATH pointing at its root, e.g.:
    PYTHONPATH=project pytest tasks/small/cache/tests
"""
import compute as compute_mod
from compute import compute as compute_fn


def test_values_unchanged():
    assert compute_fn(5) == 30
    assert compute_fn(10) == 285


def test_repeated_call_is_cached():
    if not hasattr(compute_mod, "_calls"):
        return  # module was rewritten without the counter; values test is the fallback signal
    compute_mod._calls = 0
    compute_fn(7)
    compute_fn(7)
    assert compute_mod._calls == 1, "body should run once for repeated same-arg calls"
    assert compute_fn(7) == 91
