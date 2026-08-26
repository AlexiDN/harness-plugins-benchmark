"""Stand-in for a real pytest conftest.py fixture that calls the renamed
symbol directly. Also outside the test_*.py/*_test.py naming convention the
test-impact hook greps for -- a second blind spot for the same reason as
helpers.py.
"""
from greetlib.core import build_greeting


def casual_greeting_fixture(name="fixture-user"):
    return build_greeting(name)
