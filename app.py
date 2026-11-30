from pathlib import Path
import sqlite3

from flask import Flask, render_template, jsonify, request
from pyproj import Transformer

app = Flask(__name__)

DB_PATH = Path(__file__).parent / "data" / "fish.db"

# British National Grid -> WGS84 (always_xy: x=easting, y=northing -> lon, lat)
transformer = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)


def query_db(sql, params=()):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def load_sites():
    rows = query_db(
        "SELECT SITE_ID, SITE_NAME, SITE_PARENT_NAME, N_SURVEYS, "
        "       SITE_RANKED_EASTING, SITE_RANKED_NORTHING FROM sites"
    )
    sites = []
    for r in rows:
        try:
            easting = float(r["SITE_RANKED_EASTING"])
            northing = float(r["SITE_RANKED_NORTHING"])
        except (TypeError, ValueError):
            continue  # skip rows with missing coordinates
        lon, lat = transformer.transform(easting, northing)
        sites.append({
            "id": int(r["SITE_ID"]),
            "name": r["SITE_NAME"],
            "waterbody": r["SITE_PARENT_NAME"],
            "surveys": r["N_SURVEYS"],
            "lat": lat,
            "lon": lon,
        })
    return sites


SITES = load_sites()  # converted once at startup


@app.route("/")
def home():
    return render_template("home.html")

@app.route("/info")
def info():
    return render_template("info.html")

@app.route("/data")
def data():
    return render_template("data.html")

@app.route("/map")
def map_page():
    return render_template("map.html")

@app.route("/dashboard")
def dashboard():
    site_id = request.args.get("site_id", type=int)
    site = next((s for s in SITES if s["id"] == site_id), None)
    return render_template("dashboard.html", site=site)


# ---------- APIs ----------
@app.route("/api/sites")
def api_sites():
    return jsonify(SITES)

@app.route("/api/sites/<int:site_id>/abundance")
def site_abundance(site_id):
    return jsonify(query_db(
        "SELECT EVENT_DATE_YEAR AS year, SPECIES_NAME AS species, "
        "       SUM(ALL_RUNS) AS total "
        "FROM surveys WHERE SITE_ID = ? "
        "GROUP BY EVENT_DATE_YEAR, SPECIES_NAME ORDER BY year",
        (site_id,)))

@app.route("/api/sites/<int:site_id>/lengths")
def site_lengths(site_id):
    return jsonify(query_db(
        "SELECT SPECIES_NAME AS species, FISH_LENGTH AS length, FISH_WEIGHT AS weight "
        "FROM fish WHERE SITE_ID = ? AND FISH_LENGTH IS NOT NULL",
        (site_id,)))

# Graphs API
@app.route("/api/sites/<int:site_id>/summary")
def site_summary(site_id):
    site = query_db(
        "SELECT AVG(FISH_LENGTH) AS avg_length, COUNT(FISH_LENGTH) AS n "
        "FROM fish WHERE SITE_ID = ?", (site_id,))[0]

    overall = query_db(
        "SELECT AVG(FISH_LENGTH) AS avg_length, "
        "       COUNT(FISH_LENGTH) * 1.0 / COUNT(DISTINCT SITE_ID) AS n "
        "FROM fish")[0]          # n = average fish per site

    species = query_db(
        "SELECT SPECIES_NAME AS species, COUNT(*) AS n "
        "FROM fish WHERE SITE_ID = ? GROUP BY SPECIES_NAME ORDER BY n DESC",
        (site_id,))

    return jsonify({"site": site, "overall": overall, "species": species})


if __name__ == "__main__":
    app.run(debug=True)