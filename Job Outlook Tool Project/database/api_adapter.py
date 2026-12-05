"""Match the Projections Central response to the database fields."""
from db import DB_PATH
from import_data import save_projections

def save_api_projections(data, source_url, retrieved_at, path=DB_PATH):
    # Accept the JSON dictionary returned by Projections Central.
    states = {'18': 'IN', '39': 'OH'}
    records = []
    for job in data['rows']:
        fips = str(job['STFIPS'])
        if fips not in states:
            raise ValueError('The API response must contain only Indiana or Ohio.')
        records.append({
            'soc': job['OccCode'],
            'title': job['Title'],
            'state': states[fips],
            'base_year': job['BaseYear'],
            'end_year': job['ProjYear'],
            'base_jobs': job['Base'],
            'projected_jobs': job['Projected'],
            'growth_pct': job['PercentChange'],
            'annual_openings': job['AvgAnnualOpenings'],
            'projection_source': source_url,
            'retrieved_at': retrieved_at
        })
    # Save one supplied page; request any remaining API pages separately.
    return save_projections(records, path)
