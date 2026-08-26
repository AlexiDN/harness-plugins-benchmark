from functools import lru_cache

_calls = 0


@lru_cache(maxsize=None)
def compute(n):
    global _calls
    _calls += 1
    total = 0
    for i in range(n):
        total += i * i
    return total
