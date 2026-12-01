import sqlite3


with sqlite3.connect(":memory:") as connection:
    connection.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
    connection.execute("INSERT INTO users (name) VALUES (?)", ("Ada",))
    row = connection.execute("SELECT name FROM users WHERE id = ?", (1,)).fetchone()
    assert row == ("Ada",)
