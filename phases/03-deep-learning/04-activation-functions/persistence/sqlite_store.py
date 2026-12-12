import sqlite3

class SQLiteStore:
    def __init__(self, path):
        self.conn = sqlite3.connect(path)
    def close(self):
        self.conn.close()