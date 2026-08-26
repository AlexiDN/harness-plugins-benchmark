def get_user(conn, username):
    cur = conn.execute("SELECT * FROM users WHERE username = '%s'" % username)
    return cur.fetchone()
