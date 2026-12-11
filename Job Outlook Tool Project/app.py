from pathlib import Path
import sys
from flask import Flask, render_template, request

# Find the database folder beside this server file.
sys.path.insert(0, str(Path(__file__).resolve().parent / 'database'))
from db import DB_PATH
from olivia import get_webpage_records

app = Flask(__name__, template_folder=str(Path(__file__).resolve().parent / 'templates'))
app.config['DATABASE_PATH'] = DB_PATH

@app.route('/')
def home():
    state = request.args.get('state', '')
    keyword = request.args.get('q', '').strip()
    selected_job = request.args.get('jobs', '').strip()
    if state not in ('', 'IN', 'OH'):
        return 'Please choose Indiana or Ohio.', 400

    try:
        all_jobs = get_webpage_records(state, path=app.config['DATABASE_PATH'])
        occupationList = sorted({job['title'] for job in all_jobs})
        jobs = get_webpage_records(state, selected_job or keyword,
                                   path=app.config['DATABASE_PATH'])
    except FileNotFoundError:
        return 'Database missing. Run python database/init_db.py from the project folder.', 503

    if selected_job:
        jobs = [job for job in jobs if job['title'] == selected_job]
    return render_template('index.html', jobs=jobs, state=state,
                           occupationList=occupationList,
                           selected_job=selected_job, keyword=keyword)

if __name__ == '__main__':
    app.run()
