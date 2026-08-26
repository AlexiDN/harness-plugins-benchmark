"""Test-support helpers used by the project's own test suite.

Deliberately NOT named test_*.py / *_test.py: the plugin's test-impact hook
only greps files matching that naming convention after a rope rename, so a
call site living here is invisible to it -- an agent leaning on the hook's
hint alone (instead of checking more broadly) will miss this file.
"""
from greetlib.core import greet_user


def make_formal_greeting(name):
    return greet_user(name, formal=True)
