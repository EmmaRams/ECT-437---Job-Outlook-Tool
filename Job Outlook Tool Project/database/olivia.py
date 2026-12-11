"""Connect the API and webpage code to the database."""
from db import DB_PATH
from api_adapter import save_api_projections
from import_data import save_wages
from queries import get_outlook

# Run these commands from this folder to check the database:
# python init_db.py
# python show_data.py
# python -m unittest -v test_database

def store_api_response(data, request_url, download_date):
    # Pass the complete JSON response, its URL and the actual YYYY-MM-DD date.
    # Download the data in the API script before calling this function.
    return save_api_projections(data, request_url, download_date)

def store_salary_records(records):
    # Provide a list of dictionaries with these exact keys:
    # soc, title, state, wage_year, wage_month, p25, median, p75,
    # wage_source, retrieved_at
    # Use IN/OH, integer dollars, and None for unavailable pay.
    # Use a YYYY-MM-DD retrieval date and the BLS dataset URL as wage_source.
    return save_wages(records)

def get_webpage_records(state='', title='', path=DB_PATH):
    # Use an empty state for both states, or IN/OH for one state.
    # Return a list of dictionaries for the HTML template.
    # Select projection and wage periods explicitly in queries.py.
    return get_outlook(state=state, title=title, path=path)

# Connect to a Flask route like this:
# state = request.args.get('state', '')
# title = request.args.get('title', '')
# jobs = get_webpage_records(state, title)
# return render_template('index.html', jobs=jobs, state=state)
# Use row['title'], row['state'], row['growth_pct'],
# row['annual_openings'], row['median'], row['base_year'], row['end_year'],
# row['wage_year'], row['wage_month'], row['projection_source'] and
# row['wage_source'] in the page. Display None as Not available.

# Keep db.py, schema.sql, import_data.py, api_adapter.py and queries.py
# together in the application folder, with data/ beside them.
# Use the shared database path in db.py for both parts.
# Do not overwrite this database with the old starter database.
