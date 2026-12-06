""" We connect the API and webpage code to the database."""

from datetime import date
from db import DB_PATH
from api_adapter import save_api_projections
from import_data import save_wages
from queries import get_outlook


def store_api_response(data, request_url, download_date, path=DB_PATH):
    return save_api_projections(
        data,
        request_url,
        download_date,
        path=path
    )


def store_salary_records(records, path=DB_PATH):
    # Records: soc, title, state, wage_year, wage_month, p25, median, p75,
    # wage_source, retrieved_at. Use None for unavailable pay.
    return save_wages(records, path=path)


def get_webpage_records(state="", title="", path=DB_PATH):
    return get_outlook(state=state, title=title, path=path)


def download_projections(state, path=DB_PATH):
    """Download and save projections separately from webpage requests."""
    import requests

    states = {"IN": "18", "OH": "39"}

    if state not in states:
        raise ValueError("Choose IN or OH.")

    url = (
        "https://public.projectionscentral.org/"
        "Projections/LongTermRestJson/" + states[state]
    )

    downloaded_on = date.today().isoformat()
    page = 0
    saved = 0

    while True:
        response = requests.get(
            url,
            params={"page": page, "items_per_page": 1000},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        saved += store_api_response(
            data,
            response.url,
            downloaded_on,
            path=path
        )

        total_pages = int(data.get("pager", {}).get("total_pages", 1))

        if page + 1 >= total_pages:
            break

        page += 1

    return saved


if __name__ == "__main__":
    for state in ("IN", "OH"):
        saved = download_projections(state)
        print(state, "projection records saved:", saved)
