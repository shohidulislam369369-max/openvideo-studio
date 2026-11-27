"""Small SQLite persistence layer for the starter deployment."""
import sqlite3, json
from pathlib import Path
from .config import settings

DB_PATH = Path("./openvideo.db")

def connect():
    db=sqlite3.connect(DB_PATH); db.row_factory=sqlite3.Row; return db

def init_db():
    with connect() as db:
        db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, data TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS scenes (id TEXT PRIMARY KEY, project_id TEXT NOT NULL, data TEXT NOT NULL)")

def save_job(job):
    with connect() as db: db.execute("INSERT OR REPLACE INTO jobs(id,data) VALUES(?,?)",(job['id'],json.dumps(job)))

def get_job(job_id):
    with connect() as db: row=db.execute("SELECT data FROM jobs WHERE id=?",(job_id,)).fetchone()
    return json.loads(row['data']) if row else None

def save_scene(scene):
    with connect() as db: db.execute("INSERT OR REPLACE INTO scenes(id,project_id,data) VALUES(?,?,?)",(scene['id'],scene['project_id'],json.dumps(scene)))

def list_scenes(project_id):
    with connect() as db: rows=db.execute("SELECT data FROM scenes WHERE project_id=? ORDER BY json_extract(data,'$.order'), rowid",(project_id,)).fetchall()
    return [json.loads(r['data']) for r in rows]
