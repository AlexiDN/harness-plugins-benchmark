"""Project's own smoke check, analogous to a project-owned test_*.py file.

Exercises Component directly by import, separate from registry.py's aliased
usage. If this import breaks, the whole module fails to load.
"""
from widgetlib.components import Component


def run():
    w = Component("logo", width=10, height=5)
    assert w.area() == 50
    return True
