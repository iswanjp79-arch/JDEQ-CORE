import sqlite3

class SQLiteStore:
    def __init__(self, db_path: str):
        self.db_path = db_path; self.conn = sqlite3.connect(db_path); self.cursor = self.conn.cursor()
        self._migrate()
    def _migrate(self) -> None:
        self.cursor.executescript("""CREATE TABLE IF NOT EXISTS drift_schema_migrations (version INTEGER PRIMARY KEY, applied_at_utc TEXT NOT NULL); CREATE TABLE IF NOT EXISTS drift_signals (id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL, window_end INTEGER NOT NULL, signal_name TEXT NOT NULL, metric_json TEXT NOT NULL, alert_state TEXT NOT NULL); CREATE TABLE IF NOT EXISTS drift_retrain_recommendations (id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL, window_end INTEGER NOT NULL, drift_type TEXT NOT NULL, recommendation TEXT NOT NULL);""")
        self.cursor.execute("INSERT OR IGNORE INTO drift_schema_migrations (version, applied_at_utc) VALUES (1, datetime('now'))")
        self.conn.commit()
    def record_signal(self, run_id: str, window_end: int, signal_name: str, metric_json: str, alert_state: str) -> None:
        self.cursor.execute("INSERT INTO drift_signals (run_id, window_end, signal_name, metric_json, alert_state) VALUES (?, ?, ?, ?, ?)", (run_id, window_end, signal_name, metric_json, alert_state))
        self.conn.commit()
    def close(self) -> None:
        if self.conn is not None: self.conn.close(); self.conn = None
    def __enter__(self): return self
    def __exit__(self, exc_type, exc_val, exc_tb) -> None: self.close()