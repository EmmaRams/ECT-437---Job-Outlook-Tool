"""records supplied by the csv and api script"""
import csv
import math
import re
from datetime import date
from urllib.parse import urlparse
from db import BASE_DIR, DB_PATH, connect, initialize

PROJECTION_FIELDS = ('base_year', 'end_year', 'base_jobs', 'projected_jobs', 'annual_openings')
PAY_FIELDS = ('p25', 'median', 'p75')

def clean_record(record, kind='both'):
    row = dict(record)
    row['soc'] = str(row['soc']).strip()
    row['title'] = str(row['title']).strip()
    row['state'] = str(row['state']).strip().upper()
    if not re.fullmatch(r'\d{2}-\d{4}', row['soc']) or not row['title']:
        raise ValueError('Provide a SOC code such as 15-1252 and a title.')
    if row['state'] not in ('IN', 'OH'):
        raise ValueError('Only IN and OH are supported.')
    fields, sources = [], []
    if kind in ('both', 'projections'):
        fields.extend(PROJECTION_FIELDS)
        sources.append('projection_source')
        row['growth_pct'] = float(row['growth_pct'])
        if not math.isfinite(row['growth_pct']):
            raise ValueError('Growth must be a finite percentage.')
    if kind in ('both', 'wages'):
        fields.extend(('wage_year', 'wage_month') + PAY_FIELDS)
        sources.append('wage_source')
    for field in fields:
        value = str(row[field]).strip() if row[field] is not None else ''
        row[field] = None if field in PAY_FIELDS and value == '' else int(value)
    if kind in ('both', 'projections'):
        date(row['base_year'], 1, 1)
        date(row['end_year'], 1, 1)
    if kind in ('both', 'wages'):
        date(row['wage_year'], row['wage_month'], 1)
    for field in sources:
        row[field] = str(row[field]).strip()
        url = urlparse(row[field])
        if url.scheme not in ('http', 'https') or not url.netloc:
            raise ValueError('Provide an official source URL.')
    row['retrieved_at'] = date.fromisoformat(str(row['retrieved_at'])).isoformat()
    return row

def _save(records, kind, path):
    # Check record formats before writing to the database.
    rows = [clean_record(row, kind) for row in records]
    initialize(path)
    db = connect(path)
    try:
        # Save the entire batch or roll it back if a record fails.
        with db:
            for row in rows:
                db.execute('''INSERT INTO occupations(soc, title) VALUES (:soc, :title)
                    ON CONFLICT(soc) DO UPDATE SET title=excluded.title''', row)
                if kind in ('both', 'projections'):
                    db.execute('''INSERT INTO projections VALUES (
                        :soc, :state, :base_year, :end_year, :base_jobs, :projected_jobs,
                        :growth_pct, :annual_openings, :projection_source, :retrieved_at)
                        ON CONFLICT(soc, state, base_year, end_year) DO UPDATE SET
                        base_jobs=excluded.base_jobs, projected_jobs=excluded.projected_jobs,
                        growth_pct=excluded.growth_pct, annual_openings=excluded.annual_openings,
                        source_url=excluded.source_url, retrieved_at=excluded.retrieved_at''', row)
                if kind in ('both', 'wages'):
                    db.execute('''INSERT INTO wages VALUES (
                        :soc, :state, :wage_year, :wage_month, :p25, :median, :p75,
                        :wage_source, :retrieved_at)
                        ON CONFLICT(soc, state, wage_year, wage_month) DO UPDATE SET
                        p25=excluded.p25, median=excluded.median, p75=excluded.p75,
                        source_url=excluded.source_url, retrieved_at=excluded.retrieved_at''', row)
    finally:
        db.close()
    return len(rows)

def save_projections(records, path=DB_PATH):
    """Save projections without requiring salary data."""
    return _save(records, 'projections', path)

def save_wages(records, path=DB_PATH):
    """Save salaries independently of the projection import."""
    return _save(records, 'wages', path)

def save_records(records, path=DB_PATH):
    """Save combined CSV records."""
    return _save(records, 'both', path)

def load_csv(filename=BASE_DIR / 'data' / 'sample_data.csv', path=DB_PATH):
    with open(filename, newline='', encoding='utf-8') as file:
        return save_records(csv.DictReader(file), path)
