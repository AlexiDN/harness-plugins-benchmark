class RateLimiter:
    def __init__(self, max_calls, period):
        self.max_calls = max_calls
        self.count = 0

    def allow(self, key):
        self.count += 1
        return self.count <= self.max_calls
