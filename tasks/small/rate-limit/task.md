# Implement RateLimiter.allow

Implement `RateLimiter.allow(key)` in the existing `limiter.py`. It allows at
most max_calls requests per period seconds for each key, returning True if
the call is allowed and False once the caller exceeds the limit. It
throttles abusive clients on a public API.
