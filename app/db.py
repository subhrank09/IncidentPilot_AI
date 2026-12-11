import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "incidentpilot.db"


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _columns(conn, table):
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}


def init_db():
    """Create tables and safely migrate the original SQLite memory table."""
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS incidents (
            id TEXT PRIMARY KEY, created_at TEXT, status TEXT, severity TEXT,
            service TEXT, summary TEXT, root_cause TEXT, report_json TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT,
            fingerprint TEXT,
            root_cause TEXT,
            resolution TEXT,
            created_at TEXT
        )""")
        additions = {
            "service": "TEXT DEFAULT ''",
            "symptoms_json": "TEXT DEFAULT '[]'",
            "features_json": "TEXT DEFAULT '{}'",
            "outcome": "TEXT DEFAULT 'LEGACY'",
            "approved": "INTEGER",
            "reviewer": "TEXT DEFAULT ''",
        }
        existing = _columns(c, "memory")
        for name, declaration in additions.items():
            if name not in existing:
                c.execute(f"ALTER TABLE memory ADD COLUMN {name} {declaration}")
        c.execute("CREATE INDEX IF NOT EXISTS idx_memory_service ON memory(service)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_memory_created ON memory(created_at DESC)")


def save_incident(row):
    with connect() as c:
        c.execute("""INSERT OR REPLACE INTO incidents
        (id,created_at,status,severity,service,summary,root_cause,report_json)
        VALUES (:id,:created_at,:status,:severity,:service,:summary,:root_cause,:report_json)""", row)


def get_incident(incident_id):
    with connect() as c:
        row = c.execute("SELECT * FROM incidents WHERE id=?", (incident_id,)).fetchone()
        return dict(row) if row else None


def list_incidents():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM incidents ORDER BY created_at DESC")]


def remember(incident_id, fingerprint, root_cause, resolution, *, service="", symptoms=None,
             features=None, outcome="RESOLVED_SIMULATED", approved=True, reviewer=""):
    """Persist a reviewed incident as reusable memory, including rejected decisions."""
    symptoms = sorted(set(symptoms or []))
    features = dict(features or {})
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("""INSERT INTO memory
            (incident_id,fingerprint,root_cause,resolution,created_at,service,
             symptoms_json,features_json,outcome,approved,reviewer)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (incident_id, fingerprint, root_cause, resolution, now, service,
             json.dumps(symptoms), json.dumps(features), outcome,
             1 if approved else 0, reviewer))


def _tokens(value):
    import re
    stop = {"the", "and", "for", "with", "from", "into", "due", "after", "before",
            "that", "this", "was", "were", "are", "is", "of", "in", "to", "a", "an"}
    return {t for t in re.findall(r"[a-z0-9_]+", str(value or "").lower()) if len(t) > 1 and t not in stop}


def _jaccard(left, right):
    if not left and not right:
        return 0.0
    return len(left & right) / max(len(left | right), 1)


def search_similar_memory(service, symptoms=None, root_cause="", deployment_signature="", limit=3):
    """Rank prior reviewed cases using transparent deterministic feature similarity."""
    query_symptoms = set(symptoms or [])
    query_root = _tokens(root_cause)
    query_deploy = _tokens(deployment_signature)
    with connect() as c:
        rows = c.execute("SELECT * FROM memory ORDER BY id DESC LIMIT 500").fetchall()

    ranked = []
    for raw in rows:
        item = dict(raw)
        old_service = item.get("service") or ""
        try:
            old_symptoms = set(json.loads(item.get("symptoms_json") or "[]"))
        except (TypeError, json.JSONDecodeError):
            old_symptoms = set()
        try:
            features = json.loads(item.get("features_json") or "{}")
        except (TypeError, json.JSONDecodeError):
            features = {}
        old_root = _tokens(item.get("root_cause"))
        old_deploy = _tokens(features.get("deployment_signature", ""))

        service_score = 1.0 if service and old_service and service.lower() == old_service.lower() else 0.0
        symptom_score = _jaccard(query_symptoms, old_symptoms)
        root_score = _jaccard(query_root, old_root)
        deploy_score = _jaccard(query_deploy, old_deploy)
        # Service is a strong contextual signal; symptoms and cause carry most weight.
        score = 0.25 * service_score + 0.40 * symptom_score + 0.25 * root_score + 0.10 * deploy_score
        if not old_service and item.get("fingerprint", "").count(":"):
            legacy_service = item["fingerprint"].split(":", 1)[0]
            if service and legacy_service.lower() == service.lower():
                score = max(score, 0.25)
        if score < 0.12:
            continue
        item["symptoms"] = sorted(old_symptoms)
        item["features"] = features
        item["approved"] = None if item.get("approved") is None else bool(item["approved"])
        item["similarity"] = round(score, 3)
        item["similarity_percent"] = round(score * 100)
        ranked.append(item)

    ranked.sort(key=lambda x: (x["similarity"], x.get("created_at", "")), reverse=True)
    return ranked[:max(1, min(int(limit), 10))]


def list_memory(limit=50):
    with connect() as c:
        rows = c.execute("SELECT * FROM memory ORDER BY id DESC LIMIT ?", (max(1, min(int(limit), 200)),)).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        try:
            item["symptoms"] = json.loads(item.pop("symptoms_json") or "[]")
        except (TypeError, json.JSONDecodeError):
            item["symptoms"] = []
        try:
            item["features"] = json.loads(item.pop("features_json") or "{}")
        except (TypeError, json.JSONDecodeError):
            item["features"] = {}
        item["approved"] = None if item.get("approved") is None else bool(item["approved"])
        result.append(item)
    return result


def memory_stats():
    with connect() as c:
        row = c.execute("""SELECT COUNT(*) AS total,
            SUM(CASE WHEN outcome='RESOLVED_SIMULATED' THEN 1 ELSE 0 END) AS resolved,
            SUM(CASE WHEN outcome='REJECTED_BY_HUMAN' THEN 1 ELSE 0 END) AS rejected
            FROM memory""").fetchone()
    return {"total": row["total"] or 0, "resolved": row["resolved"] or 0,
            "rejected": row["rejected"] or 0}


def find_memory(fingerprint):
    """Backward-compatible exact lookup for older callers."""
    with connect() as c:
        rows = c.execute("SELECT * FROM memory WHERE fingerprint=? ORDER BY id DESC LIMIT 3", (fingerprint,)).fetchall()
        return [dict(r) for r in rows]
