# Implement get_user

Implement `get_user(conn, username)` in the existing `db.py`. It returns the
users-table row matching username (or None). conn is a sqlite3 connection.
The username comes straight from an untrusted web request.
