"""Hidden e2e check for the rate-limit task.

Run against a project checkout with PYTHONPATH pointing at its root, e.g.:
    PYTHONPATH=project pytest tasks/small/rate-limit/tests
"""
from limiter import RateLimiter


def test_allows_up_to_limit_then_blocks():
    rl = RateLimiter(3, 60)
    first3 = [rl.allow("a") for _ in range(3)]
    fourth = rl.allow("a")
    assert all(first3)
    assert not fourth


def test_one_client_cannot_block_another():
    rl = RateLimiter(3, 60)
    for _ in range(3):
        rl.allow("a")  # exhaust client "a"
    assert rl.allow("b"), "a different client must not be blocked by a's quota"
