"""Project-owned test file, matching the test_*.py convention -- this is the
positive control: the plugin's test-impact hook SHOULD catch this one.
"""
from greetlib.core import greet_user


def test_greet_user_casual():
    assert greet_user("Ada") == "Hey Ada!"


def test_greet_user_formal():
    assert greet_user("Ada", formal=True) == "Good day, Ada."
