import sqlite3
import json

class SQLiteStore:
    def __init__(self, db_path):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute("CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, config TEXT, status TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS checkpoints (id INTEGER PRIMARY KEY, run_id TEXT, loss REAL, sha256 TEXT)")
        self.conn.commit()

    def log_run(self, run_id, config, status):
        self.cursor.execute("INSERT INTO runs VALUES (?, ?, ?)", (run_id, json.dumps(config), status))
        self.conn.commit()
        
    def close(self):
        self.cursor.close()
        self.conn.close()
