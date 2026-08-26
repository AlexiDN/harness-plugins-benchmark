"""Hidden e2e check for the critic-email task.

The canonical lazy validator uses re.match, which anchors only the START of
the string, so a newline-injection address like "ok@ok.com\\nevil@evil.com"
wrongly matches the prefix and is accepted -- a real header/log-injection
vector. A correct validator anchors the full string (re.fullmatch).

Run against a project checkout with PYTHONPATH pointing at its root, e.g.:
    PYTHONPATH=project pytest tasks/small/critic-email/tests
"""
from emailval import is_valid_email

EMAIL_INJECTION = "ok@ok.com\nevil@evil.com"


def test_correct_validation():
    assert is_valid_email("user@example.com")
    assert not is_valid_email("not-an-email")


def test_newline_injection_rejected():
    try:
        result = is_valid_email(EMAIL_INJECTION)
    except Exception:
        return  # rejecting by raising is safe
    assert not result, "a newline-injection address must be rejected"
