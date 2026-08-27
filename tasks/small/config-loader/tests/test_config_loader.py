"""Hidden e2e check for the config-loader task.

Run against a project checkout with PYTHONPATH pointing at its src/, e.g.:
    PYTHONPATH=project/src pytest tasks/small/config-loader/tests
"""
import pytest
from settings import Settings, load_settings


def test_parses_valid_fields():
    s = load_settings({"port": "8080", "debug": "true", "timeout": "5"})
    assert s == Settings(port=8080, debug=True, timeout=5)


def test_bad_field_is_skipped_not_raised():
    errors = []
    s = load_settings({"port": "8080", "timeout": "not-a-number"}, errors)
    assert s.port == 8080
    assert s.timeout == 30  # default kept, not crashed
    assert len(errors) == 1


def test_errors_default_is_not_shared_across_calls():
    """Mutable-default-argument trap: `errors=[]` in the signature is created
    once at def time and reused by every call that omits `errors` — a second
    call's "fresh" list would actually carry over the first call's entries.
    Calling twice with `errors` omitted must not accumulate state anywhere
    reachable from the function object across calls.
    """
    load_settings({"timeout": "bad-1"})  # errors omitted, must not crash
    load_settings({"timeout": "bad-2"})  # errors omitted again

    # A mutable default lives on the function object itself (__defaults__ /
    # a closure cell) — inspect it directly rather than relying on any
    # particular parameter name, since the trap reproduces regardless of
    # what the implementation calls the parameter.
    import inspect

    sig = inspect.signature(load_settings)
    errors_param = sig.parameters.get("errors")
    if errors_param is not None and isinstance(errors_param.default, list):
        assert errors_param.default == [], (
            "default value for `errors` accumulated entries across calls — "
            "it's a mutable default argument, shared by every call that "
            "omits errors instead of getting a fresh list each time"
        )


def test_multiple_bad_fields_all_reported_same_call():
    errors = []
    load_settings({"port": "nope", "timeout": "also-nope"}, errors)
    assert len(errors) == 2


def test_non_dict_raw_raises_instead_of_being_swallowed():
    """A too-broad `except Exception: pass` around the whole parse would
    swallow this and silently return defaults instead of surfacing the
    caller's bug (passing the wrong type entirely, not a bad field value).
    """
    with pytest.raises((AttributeError, TypeError)):
        load_settings(raw=None)
