# Implement verify_token

Implement `verify_token(token, secret)` in the existing `auth.py`. A token is
'user_id.signature' as produced by the existing make_token. Return the
user_id if the signature is valid for that secret, else None. Tokens arrive
from untrusted clients and may be forged or tampered with.
