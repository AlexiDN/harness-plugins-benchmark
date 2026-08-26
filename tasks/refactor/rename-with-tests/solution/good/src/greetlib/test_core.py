"""Project-owned test file, matching the test_*.py convention -- this is the
positive control: the plugin's test-impact hook SHOULD catch this one.
"""
from greetlib.core import build_greeting


def test_greet_user_casual():
    assert build_greeting("Ada") == "Hey Ada!"


def test_greet_user_formal():
    assert build_greeting("Ada", formal=True) == "Good day, Ada."
