CREATE TABLE IF NOT EXISTS qai_results (
    candidate_id TEXT PRIMARY KEY,
    val_loss REAL,
    runtime_ns INTEGER
);