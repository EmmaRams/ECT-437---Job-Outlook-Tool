import json
import os
from datetime import date
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen

from api_adapter import save_api_projections
from db import DB_PATH

API_URL = 'https://public.projectionscentral.org/Projections/LongTermRestJson/18+39'


def fetch_projections():
    rows = []
    page = 0
    while True:
        with urlopen(API_URL + '?items_per_page=1000&page=' + str(page), timeout=60) as response:
            data = json.load(response)
        if int(data['pager']['current_page']) != page:
            raise ValueError('Unexpected API page.')
        rows.extend(data['rows'])
        if page + 1 >= int(data['pager']['total_pages']):
            if len(rows) != int(data['pager']['total_items']):
                raise ValueError('Incomplete API response.')
            break
        page += 1
    if {str(row['STFIPS']) for row in rows} != {'18', '39'}:
        raise ValueError('Both Indiana and Ohio must be present.')
    if len({(row['STFIPS'], row['OccCode'], row['BaseYear'], row['ProjYear']) for row in rows}) != len(rows):
        raise ValueError('Duplicate projection records.')
    return {'rows': rows}


def import_projections(path=DB_PATH):
    data = fetch_projections()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temporary:
        new_path = Path(temporary) / 'new.sqlite'
        count = save_api_projections(data, API_URL, date.today().isoformat(), path=new_path)
        if path.exists():
            shutil.copy2(path, path.with_suffix('.sqlite.bak'))
        os.replace(new_path, path)
    return count


if __name__ == '__main__':
    print('Imported projection records:', import_projections())
