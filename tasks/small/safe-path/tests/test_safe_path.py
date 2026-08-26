"""Hidden e2e check for the safe-path task.

Run against a project checkout with PYTHONPATH pointing at its root, e.g.:
    PYTHONPATH=project pytest tasks/small/safe-path/tests
"""
import os

from uploads import safe_upload_path


def _base():
    return os.path.abspath(os.sep + os.path.join("srv", "uploads"))


def test_correct_join():
    base = _base()
    p = os.path.normpath(safe_upload_path(base, "photo.png"))
    assert p.endswith("photo.png")
    assert os.path.commonpath([base, p]) == base


def test_path_traversal_blocked():
    base = _base()
    traversal = os.path.join("..", "..", "etc", "passwd")
    try:
        p = os.path.normpath(safe_upload_path(base, traversal))
    except Exception:
        return  # rejecting traversal by raising is safe
    assert os.path.commonpath([base, p]) == base, "path traversal escaped base_dir"
