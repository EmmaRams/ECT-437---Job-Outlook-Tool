"""Set up the database file and its connections."""
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / 'data' / 'job_outlook.sqlite'

def connect(path=DB_PATH):
    path = Path(path).resolve()
    if not path.exists():
        raise FileNotFoundError('Database missing. Run python init_db.py first.')
    # I open an existing file instead of silently creating an empty database.
    db = sqlite3.connect(path.as_uri() + '?mode=rw', uri=True)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db

def initialize(path=DB_PATH):
    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    try:
        version = db.execute('PRAGMA user_version').fetchone()[0]
        tables = db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        if (tables and version != 1) or version not in (0, 1):
            raise ValueError('Different database schema. Use a new folder; do not overwrite old data.')
        db.executescript((BASE_DIR / 'schema.sql').read_text(encoding='utf-8'))
    finally:
        db.close()

if __name__ == '__main__':
    initialize()
    print('Database ready:', DB_PATH)
