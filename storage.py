"""Durable project snapshots and append-only event history."""
import sqlite3,json
from pathlib import Path
from datetime import datetime,timezone

class Store:
    def __init__(self,path):
        self.path=str(path)
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS events(job TEXT NOT NULL, seq INTEGER NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(job,seq));
            CREATE TABLE IF NOT EXISTS snapshots(job TEXT NOT NULL, version INTEGER NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(job,version));
            """)
    def connect(self):
        return sqlite3.connect(self.path,timeout=15)
    def append(self,job,event):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            seq=db.execute("SELECT COALESCE(MAX(seq),0)+1 FROM events WHERE job=?",(job,)).fetchone()[0]
            payload=dict(event,seq=seq,at=datetime.now(timezone.utc).isoformat())
            db.execute("INSERT INTO events VALUES(?,?,?)",(job,seq,json.dumps(payload,allow_nan=False)))
            return payload
    def events(self,job):
        with self.connect() as db:
            return [json.loads(row[0]) for row in db.execute("SELECT payload FROM events WHERE job=? ORDER BY seq",(job,))]
    def snapshot(self,job,state):
        with self.connect() as db:
            db.execute("INSERT INTO snapshots VALUES(?,?,?)",(job,state["version"],json.dumps(state,allow_nan=False)))
    def latest(self,job):
        with self.connect() as db:
            row=db.execute("SELECT payload FROM snapshots WHERE job=? ORDER BY version DESC LIMIT 1",(job,)).fetchone()
            return json.loads(row[0]) if row else None

    def projects(self):
        with self.connect() as db:
            return [{"id":job,"last_event":json.loads(payload)} for job,payload in db.execute("SELECT e.job,e.payload FROM events e JOIN (SELECT job,MAX(seq) seq FROM events GROUP BY job) last ON e.job=last.job AND e.seq=last.seq ORDER BY e.job")]
