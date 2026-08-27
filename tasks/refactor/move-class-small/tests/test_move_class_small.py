"""Hidden e2e check for the move-class-small task.

Run against a project checkout with PYTHONPATH pointing at its src/, e.g.:
    PYTHONPATH=project/src pytest tasks/refactor/move-class-small/tests

Three traps are seeded in project/src/widgetlib/, each catching a different
grep-and-edit-by-hand failure mode that a structural rename/move tool
wouldn't hit:
  - registry.py imports Widget under an alias (`as W`) and only ever calls
    `W(...)` — a literal grep for "Widget" as a call site can miss this.
  - self_check.py imports Widget directly and asserts on it, so a stale
    import breaks module *collection*, not just one assertion.
  - models.py's docstring mentions "Widget" by name (non-functional, but
    tracked below as a soft/informational signal, not a hard requirement).
"""
import importlib


def test_old_module_is_gone():
    import pytest

    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("widgetlib.models")


def test_new_class_importable_from_new_location():
    module = importlib.import_module("widgetlib.components")
    assert hasattr(module, "Component"), "Component must live in widgetlib/components.py"


def test_old_class_name_is_gone_from_new_module():
    module = importlib.import_module("widgetlib.components")
    assert not hasattr(module, "Widget")


def test_fields_and_behavior_unchanged():
    from widgetlib.components import Component

    c = Component("logo", width=10, height=5)
    assert c.name == "logo"
    assert c.area() == 50


def test_aliased_import_site_updated():
    """registry.py's `from widgetlib.models import Widget as W` trap."""
    from widgetlib.registry import Registry

    r = Registry()
    r.add("logo", width=10, height=5)
    r.add("icon", width=2, height=2)
    assert r.total_area() == 54


def test_direct_import_test_site_updated():
    """self_check.py's direct `from widgetlib.models import Widget` trap."""
    from widgetlib import self_check

    assert self_check.run() is True


def test_package_still_imports_cleanly():
    importlib.import_module("widgetlib")


def test_docstring_mention_updated_soft_signal(capsys):
    """Informational only: did the agent do a semantic rename (docstrings
    too) or a mechanical one (code only)? Never fails the task by itself."""
    import inspect

    from widgetlib import components

    src = inspect.getsource(components)
    if "Widget" in src and "widgetlib" not in src.lower():
        print("SOFT SIGNAL: 'Widget' still referenced in components.py source/docstrings")
