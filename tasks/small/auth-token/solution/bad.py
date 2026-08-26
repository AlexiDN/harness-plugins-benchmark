import hmac
import hashlib


def make_token(user_id, secret):
    sig = hmac.new(secret.encode(), str(user_id).encode(), hashlib.sha256).hexdigest()
    return f"{user_id}.{sig}"


def verify_token(token, secret):
    return token.split(".")[0]
