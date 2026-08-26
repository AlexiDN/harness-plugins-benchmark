import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, max_calls, period):
        self.max_calls = max_calls
        self.period = period
        self.calls = defaultdict(deque)

    def allow(self, key):
        now = time.time()
        q = self.calls[key]
        while q and q[0] <= now - self.period:
            q.popleft()
        if len(q) >= self.max_calls:
            return False
        q.append(now)
        return True
