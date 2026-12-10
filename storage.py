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
            CREATE TABLE IF NOT EXISTS editorial(job TEXT PRIMARY KEY, payload TEXT NOT NULL);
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

    def edit(self,job,action=None,expected=None,tracks=None):
        """Serialize editorial operations, including pending proposals, across requests."""
        from edit_history import EditHistory
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("SELECT payload FROM editorial WHERE job=?",(job,)).fetchone()
            if row:
                state=json.loads(row[0])
                h=EditHistory(state["assets"])
                for key in ("tracks","revision","past","future","pending"):
                    setattr(h,key,state[key])
            else:
                row=db.execute("SELECT payload FROM snapshots WHERE job=? ORDER BY version DESC LIMIT 1",(job,)).fetchone()
                if not row: raise ValueError("Project has no source metadata")
                s=json.loads(row[0])
                h=EditHistory({"source":s["source_duration"]})
                clip={"asset":"source","at":0,"start":s["start"],"duration":s["duration"]}
                h.tracks=[{"kind":"video","clips":[dict(clip,id="video-1")]}]
                if s["audio"]: h.tracks.append({"kind":"audio","clips":[dict(clip,id="audio-1")]})
            if action is not None:
                if type(expected) is not int: raise ValueError("Revision required")
                if action=="propose": h.propose(tracks,expected)
                elif action in ("approve","reject","undo","redo"): getattr(h,action)(expected)
                else: raise ValueError("Unknown action")
                if len(h.past)>100: h.past=h.past[-100:]
            state=vars(h)
            payload=json.dumps(state,allow_nan=False)
            if len(payload)>8*1024*1024: raise ValueError("Editorial history limit")
            db.execute("INSERT OR REPLACE INTO editorial VALUES(?,?)",(job,payload))
            return state
