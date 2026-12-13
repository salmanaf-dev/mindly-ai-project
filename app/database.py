import sqlite3

from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    schema = """
CREATE TABLE IF NOT EXISTS screening_audit (
    respondent_id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    category TEXT NOT NULL CHECK (category IN ('rendah', 'sedang', 'tinggi'))
);
CREATE TABLE IF NOT EXISTS counselor_priority (
    respondent_id TEXT PRIMARY KEY REFERENCES screening_audit(respondent_id) ON DELETE CASCADE,
    high_probability REAL NOT NULL CHECK (high_probability BETWEEN 0 AND 1)
);
CREATE TABLE IF NOT EXISTS screening_confidence (
    respondent_id TEXT PRIMARY KEY REFERENCES screening_audit(respondent_id) ON DELETE CASCADE,
    probability REAL NOT NULL CHECK (probability BETWEEN 0 AND 1)
);
CREATE TABLE IF NOT EXISTS counselors (
    username TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);
"""
    db.executescript(schema)

    # Salin data lama dari counselor_priority jika belum ada di screening_confidence
    db.execute(
        "INSERT OR IGNORE INTO screening_confidence (respondent_id, probability) "
        "SELECT respondent_id, high_probability FROM counselor_priority"
    )


def upsert_counselor(username, password_hash):
    db = get_db()
    with db:
        db.execute(
            "INSERT INTO counselors (username, password_hash) VALUES (?, ?) "
            "ON CONFLICT(username) DO UPDATE SET password_hash = excluded.password_hash",
            (username, password_hash),
        )


def get_counselor_hash(username):
    row = (
        get_db()
        .execute("SELECT password_hash FROM counselors WHERE username = ?", (username,))
        .fetchone()
    )
    return row["password_hash"] if row else None


def save_screening(respondent_id, prediction):
    db = get_db()
    category = prediction["category"]
    probs = prediction.get("probabilities", {})
    category_prob = probs.get(category)

    with db:
        db.execute(
            "INSERT INTO screening_audit (respondent_id, category) VALUES (?, ?)",
            (respondent_id, category),
        )
        if category_prob is not None:
            db.execute(
                "INSERT INTO screening_confidence (respondent_id, probability) VALUES (?, ?)",
                (respondent_id, category_prob),
            )
        if category == "tinggi":
            db.execute(
                "INSERT INTO counselor_priority (respondent_id, high_probability) VALUES (?, ?)",
                (respondent_id, probs["tinggi"]),
            )


def priority_rows():
    return (
        get_db()
        .execute(
            "SELECT a.respondent_id, a.created_at, p.high_probability "
            "FROM counselor_priority p JOIN screening_audit a USING (respondent_id) "
            "ORDER BY p.high_probability DESC, a.created_at, a.respondent_id"
        )
        .fetchall()
    )


def list_screening_history(category_filter="all", risk_sort="risk_desc", time_sort="newest"):
    allowed_categories = {"rendah", "sedang", "tinggi"}
    where_clause = ""
    params = []

    if category_filter in allowed_categories:
        where_clause = "WHERE a.category = ?"
        params.append(category_filter)

    risk_rank = (
        "CASE a.category "
        "WHEN 'tinggi' THEN 3 "
        "WHEN 'sedang' THEN 2 "
        "WHEN 'rendah' THEN 1 "
        "ELSE 0 END"
    )
    prob_expr = "COALESCE(c.probability, p.high_probability, -1)"
    time_expr = "a.created_at DESC" if time_sort == "newest" else "a.created_at ASC"

    order_parts = []
    if risk_sort == "risk_desc":
        order_parts.append(f"{risk_rank} DESC, {prob_expr} DESC")
    elif risk_sort == "risk_asc":
        order_parts.append(f"{risk_rank} ASC, {prob_expr} ASC")

    order_parts.append(time_expr)
    order_parts.append("a.respondent_id")
    order_clause = ", ".join(order_parts)

    query = (
        "SELECT a.respondent_id, a.created_at, a.category, "
        "COALESCE(c.probability, p.high_probability) AS probability "
        "FROM screening_audit a "
        "LEFT JOIN screening_confidence c USING (respondent_id) "
        "LEFT JOIN counselor_priority p USING (respondent_id) "
        f"{where_clause} "
        f"ORDER BY {order_clause}"
    )
    return get_db().execute(query, params).fetchall()


def purge_old_records(days=90):
    db = get_db()
    safe_days = max(0, int(days))
    with db:
        if safe_days == 0:
            cursor = db.execute("DELETE FROM screening_audit")
        else:
            cursor = db.execute(
                "DELETE FROM screening_audit WHERE created_at < strftime('%Y-%m-%dT%H:%M:%fZ', 'now', ?)",
                (f"-{safe_days} days",),
            )
    return cursor.rowcount


def class_counts():
    return {
        row["category"]: row["total"]
        for row in get_db().execute(
            "SELECT category, COUNT(*) AS total FROM screening_audit GROUP BY category"
        )
    }