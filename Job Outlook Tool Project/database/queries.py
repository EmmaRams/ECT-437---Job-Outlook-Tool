"""Read current data or the original starter database without changing records."""
from db import DB_PATH, connect


def get_outlook(state='', title='', base_year=2024, end_year=2034,
                wage_year=2025, wage_month=5, path=DB_PATH):
    if state not in ('', 'IN', 'OH'):
        raise ValueError('State must be IN, OH, or an empty string for both.')

    db = connect(path)
    try:
        columns = {
            table: {row['name'] for row in db.execute('PRAGMA table_info(' + table + ')')}
            for table in ('occupations', 'projections', 'wages')
        }
        required = {
            'occupations': {'soc', 'title'},
            'projections': {'soc', 'state', 'growth_pct', 'annual_openings'},
            'wages': {'soc', 'state', 'median'},
        }
        for table, names in required.items():
            missing = names - columns[table]
            if missing:
                raise ValueError('Database table ' + table + ' is missing: ' + ', '.join(sorted(missing)))

        legacy = not ({'base_year', 'end_year'} & columns['projections'])
        if legacy:
            # Starter records have no dates or employment totals; leave those unknown.
            sql = '''SELECT o.soc, o.title, p.state,
                            NULL AS base_year, NULL AS end_year,
                            NULL AS base_jobs, NULL AS projected_jobs,
                            p.growth_pct, p.annual_openings,
                            NULL AS projection_source, NULL AS projection_retrieved_at,
                            NULL AS p25, w.median, NULL AS p75,
                            NULL AS wage_year, NULL AS wage_month,
                            NULL AS wage_source, NULL AS wage_retrieved_at
                     FROM occupations o JOIN projections p ON p.soc=o.soc
                     LEFT JOIN wages w ON w.soc=p.soc AND w.state=p.state
                     WHERE 1=1'''
            values = []
        else:
            current = {
                'projections': {'base_year', 'end_year', 'base_jobs', 'projected_jobs',
                                'source_url', 'retrieved_at'},
                'wages': {'p25', 'p75', 'wage_year', 'wage_month', 'source_url', 'retrieved_at'},
            }
            for table, names in current.items():
                missing = names - columns[table]
                if missing:
                    raise ValueError('Database table ' + table + ' has an incomplete schema: '
                                     + ', '.join(sorted(missing)))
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
        return [dict(row) for row in db.execute(sql + ' ORDER BY o.title, p.state', values)]
    finally:
        db.close()
