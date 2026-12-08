from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from jobfeed.feed import load, search


BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, static_folder="static", static_url_path="")


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/jobs")
def jobs():
    jobs = load(str(BASE_DIR / "data" / "jobs.json"))
    city = request.args.get("city") or None
    role = request.args.get("q") or None

    fresher_value = request.args.get("fresher_only", "true").lower()
    fresher_only = fresher_value not in {"0", "false", "no"}

    return jsonify(search(jobs, city=city, role_contains=role, fresher_only=fresher_only))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
