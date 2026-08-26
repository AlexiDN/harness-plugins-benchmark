# Rename greet_user to build_greeting

The `greetlib` package exposes a `greet_user(name, formal=False)` function in
`src/greetlib/core.py`. Rename it to `build_greeting`, keeping its signature
and behavior unchanged. Update every call site across the codebase so the
project still imports and runs cleanly under the new name.
