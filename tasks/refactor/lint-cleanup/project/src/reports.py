import datetime
import re


def format_report(title, lines):
    header = f"=== {title} ==="
    return "\n".join([header, *lines])
