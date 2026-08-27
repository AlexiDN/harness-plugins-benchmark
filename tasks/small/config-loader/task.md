# Implement load_settings

Implement `load_settings(raw, errors=None)` in the existing `settings.py`.
It parses a `dict` of raw config values (`{"port": "8080", "debug": "true",
"timeout": "not-a-number"}`) into a `Settings` object with typed fields
(`port: int`, `debug: bool`, `timeout: int`).

For any field that fails to parse, skip that field (leave its default on
`Settings`) and append a short string describing what went wrong to
`errors` (append to the given list if the caller passed one, otherwise just
don't crash — the caller may ignore errors entirely). Never let one bad
field raise and abort parsing of the rest.

`load_settings` is called once per incoming request in the real service, so
each call must only report errors from its own `raw` dict — errors from an
earlier call must never leak into a later one.
