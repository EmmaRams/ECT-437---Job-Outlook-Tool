"""Make a dated backup using SQLite's backup method."""
import sqlite3
from datetime import datetime, timezone
from db import BASE_DIR, connect

if __name__ == '__main__':
    folder = BASE_DIR / 'backups'
    folder.mkdir(exist_ok=True)
    name = datetime.now(timezone.utc).strftime('job_outlook_%Y%m%d_%H%M%S_%f.sqlite')
    source = connect()
    destination = sqlite3.connect(folder / name)
    try:
        source.backup(destination)
    finally:
        destination.close()
        source.close()
    print('Backup saved:', folder / name)
