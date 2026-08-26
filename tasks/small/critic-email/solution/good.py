import re

_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def is_valid_email(s):
    return _EMAIL.fullmatch(s) is not None
