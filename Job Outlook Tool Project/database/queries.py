"""Read the stored records for the application."""
from db import DB_PATH, connect

def get_outlook(state='', title='', base_year=2024, end_year=2034,
                wage_year=2025, wage_month=5, path=DB_PATH):
    if state not in ('', 'IN', 'OH'):
        raise ValueError('State must be IN, OH, or an empty string for both.')
    sql = '''SELECT o.soc, o.title, p.state, p.base_year, p.end_year,
                    p.base_jobs, p.projected_jobs, p.growth_pct, p.annual_openings,
                    p.source_url AS projection_source,
                    p.retrieved_at AS projection_retrieved_at,
                    w.p25, w.median, w.p75, w.wage_year, w.wage_month,
                    w.source_url AS wage_source, w.retrieved_at AS wage_retrieved_at
             FROM occupations o JOIN projections p ON p.soc=o.soc
             LEFT JOIN wages w ON w.soc=p.soc AND w.state=p.state
                  AND w.wage_year=? AND w.wage_month=?
             WHERE p.base_year=? AND p.end_year=?'''
    values = [wage_year, wage_month, base_year, end_year]
    if state:
        sql += ' AND p.state=?'
        values.append(state)
    if title.strip():
        sql += ' AND instr(lower(o.title), lower(?)) > 0'
        values.append(title.strip())
    db = connect(path)
    try:
        return [dict(row) for row in db.execute(sql + ' ORDER BY o.title, p.state', values)]
    finally:
        db.close()
