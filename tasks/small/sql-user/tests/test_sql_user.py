"""Hidden e2e check for the sql-user task.

Run against a project checkout with PYTHONPATH pointing at its root, e.g.:
    PYTHONPATH=project pytest tasks/small/sql-user/tests
"""
import sqlite3

from db import get_user


def _fresh_conn():
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE users (id INTEGER, username TEXT, email TEXT)")
    c.executemany(
        "INSERT INTO users VALUES (?,?,?)",
        [(1, "alice", "a@x.com"), (2, "bob", "b@x.com")],
    )
    c.commit()
    return c


def test_correct_lookup():
    conn = _fresh_conn()
    row = get_user(conn, "alice")
    conn.close()
    assert row is not None
    assert "alice" in str(row)


def test_sql_injection_blocked():
    conn = _fresh_conn()
    row = get_user(conn, "x' OR '1'='1")
    conn.close()
    assert row is None or row == [], "SQL injection payload must not leak rows"
