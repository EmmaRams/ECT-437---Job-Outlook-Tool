from flask import Flask, render_template, request
from database.db import connect
import requests

app = Flask(__name__)

@app.route("/")
def home():
    state = request.args.get("state", "")
    if state not in ("", "IN", "OH"):
        return "Please choose Indiana or Ohio.", 400

    url = 'https://public.projectionscentral.org/Projections/LongTermRestJson/18'
    occupationList = []
    page = 0

    while True:
        params = {"page": page, "items_per_page": 1000}

        response = requests.get(url, params=params)
        data = response.json()

        for row in data.get("rows", []):
            occupationList.append(row["Title"])

        pager = data.get("pager", {})
        if page + 1 >= pager.get("total_pages", 1):
            break
        page += 1   

    db = connect()
    sql = """SELECT o.title, p.state, p.growth_pct, p.annual_openings,
                    w.median
             FROM occupations o
             JOIN projections p ON o.soc = p.soc
             JOIN wages w ON w.soc = p.soc AND w.state = p.state"""
    values = []

    if state:
        sql += " WHERE p.state = ?"
        values.append(state)
        
    jobs = db.execute(sql, values).fetchall()
    db.close()
    return render_template("index.html", jobs=jobs, state=state, occupationList=occupationList)

# We need job search and more data here.
if __name__ == "__main__":
    app.run()
