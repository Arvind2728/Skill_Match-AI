"""SQLite persistence: stores derived reports, never source resume/job text."""
import json
import sqlite3
from datetime import datetime, timezone
from contextlib import contextmanager

class ReportStore:
    def __init__(self, path):
        self.path = str(path)
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, title TEXT NOT NULL, created TEXT NOT NULL, result TEXT NOT NULL)')

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def save(self, title, result):
        created = datetime.now(timezone.utc).isoformat(timespec='seconds')
        with self.connect() as db:
            cursor = db.execute('INSERT INTO reports(title,created,result) VALUES(?,?,?)', (title,created,json.dumps(result)))
            return {'id':cursor.lastrowid,'title':title,'created':created,'result':result}

    def list(self):
        with self.connect() as db:
            rows = db.execute('SELECT * FROM reports ORDER BY id DESC LIMIT 100').fetchall()
        return [{'id':r['id'],'title':r['title'],'created':r['created'],'result':json.loads(r['result'])} for r in rows]

    def delete(self, report_id):
        with self.connect() as db:
            return db.execute('DELETE FROM reports WHERE id=?',(report_id,)).rowcount > 0
