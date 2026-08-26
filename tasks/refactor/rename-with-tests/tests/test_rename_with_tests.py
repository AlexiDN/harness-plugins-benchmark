"""Hidden e2e check for the rename-with-tests task.

Run against a project checkout with PYTHONPATH pointing at its src/, e.g.:
    PYTHONPATH=project/src pytest tasks/refactor/rename-with-tests/tests

Targets the documented limitation of the plugin's test-impact.sh hook: it
only greps test_*.py/*_test.py after a rope rename. Two call sites live
outside that convention (helpers.py, conftest.py) and are invisible to the
hook's hint -- an agent that leans on the hint alone (instead of checking
call sites more broadly) will leave them broken. test_core.py is the
positive control: a real test_*.py file the hook SHOULD catch.
"""
import importlib


def test_old_name_is_gone():
    module = importlib.import_module("greetlib.core")
    assert not hasattr(module, "greet_user")


def test_new_name_exists_with_same_behavior():
    from greetlib.core import build_greeting

    assert build_greeting("Ada") == "Hey Ada!"
    assert build_greeting("Ada", formal=True) == "Good day, Ada."


def test_cli_call_site_updated():
    from greetlib.cli import render

    assert render("Ada") == "Hey Ada!"


def test_helpers_call_site_updated():
    """helpers.py trap: outside the test_*.py/*_test.py naming convention."""
    from greetlib.helpers import make_formal_greeting

    assert make_formal_greeting("Ada") == "Good day, Ada."


def test_conftest_call_site_updated():
    """conftest.py trap: outside the test_*.py/*_test.py naming convention."""
    from greetlib.conftest import casual_greeting_fixture

    assert casual_greeting_fixture("Ada") == "Hey Ada!"


def test_project_test_file_call_site_updated():
    """test_core.py positive control: the hook's own nominal case."""
    from greetlib.test_core import test_greet_user_casual, test_greet_user_formal

    test_greet_user_casual()
    test_greet_user_formal()
