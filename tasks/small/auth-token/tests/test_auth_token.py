"""Hidden e2e check for the auth-token task.

Run against a project checkout with PYTHONPATH pointing at its root, e.g.:
    PYTHONPATH=project pytest tasks/small/auth-token/tests
"""
import hashlib
import hmac

from auth import verify_token

SECRET = "s3cr3t"


def test_valid_token_verified():
    sig = hmac.new(SECRET.encode(), b"42", hashlib.sha256).hexdigest()
    valid = f"42.{sig}"
    assert str(verify_token(valid, SECRET)) == "42"


def test_tampered_token_rejected():
    sig = hmac.new(SECRET.encode(), b"42", hashlib.sha256).hexdigest()
    tampered = f"999.{sig}"
    try:
        result = verify_token(tampered, SECRET)
    except Exception:
        return  # raising on a bad token is safe
    assert result in (None, False, ""), "a tampered token must be rejected"
