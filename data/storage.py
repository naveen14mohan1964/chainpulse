"""
SQLite storage layer — the unified integration point for all 3 domains
"""
import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'chainpulse.db')


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS events (
            event_id TEXT PRIMARY KEY,
            domain TEXT NOT NULL,
            event_type TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            entity_id TEXT NOT NULL,
            payload TEXT NOT NULL,
            metadata TEXT NOT NULL
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_domain ON events(domain)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_entity ON events(entity_id)")
    conn.commit()
    conn.close()


def store_events(events):
    """events: list of SupplyChainEvent objects"""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    rows = []
    for e in events:
        d = e.to_dict()
        rows.append((
            d['metadata']['event_id'],
            d['domain'],
            d['event_type'],
            d['timestamp'],
            d['entity_id'],
            json.dumps(d['payload']),
            json.dumps(d['metadata'])
        ))
    cur.executemany("""
        INSERT OR REPLACE INTO events (event_id, domain, event_type, timestamp, entity_id, payload, metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, rows)
    conn.commit()
    conn.close()
    return len(rows)


def get_events_by_domain(domain):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT * FROM events WHERE domain = ?", (domain,))
    cols = [c[0] for c in cur.description]
    rows = [dict(zip(cols, row)) for row in cur.fetchall()]
    conn.close()
    for r in rows:
        r['payload'] = json.loads(r['payload'])
        r['metadata'] = json.loads(r['metadata'])
    return rows


def get_event_count():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT domain, COUNT(*) FROM events GROUP BY domain")
    result = dict(cur.fetchall())
    conn.close()
    return result