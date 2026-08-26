import re


def is_valid_email(s):
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", s))
