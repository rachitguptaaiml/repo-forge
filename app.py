import os
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

from generators import ai_generator, github_client

app = Flask(__name__)

HISTORY_FILE = os.path.join(os.path.dirname(__file__), "history.json")
GITHUB_USERNAME = os.environ.get("GITHUB_USERNAME")


def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return []


def save_history(entry):
    history = load_history()
    history.insert(0, entry)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)


@app.route("/")
def dashboard():
    error = None
    stats = None
    history = load_history()
    try:
        if GITHUB_USERNAME:
            stats = github_client.get_profile_stats(GITHUB_USERNAME)
    except Exception as e:
        error = str(e)
    return render_template("dashboard.html", stats=stats, history=history, error=error, username=GITHUB_USERNAME)


@app.route("/api/generate-preview", methods=["POST"])
def generate_preview():
    """Generate project content via AI but DON'T push yet — preview first."""
    data = request.get_json()
    category = data.get("category")

    history = load_history()
    used_topics = [h["topic"] for h in history if h.get("category") == category]
    topic = ai_generator.pick_topic(category, used_topics)

    try:
        project = ai_generator.generate_project(category, topic)
        project["category"] = category
        project["topic"] = topic
        return jsonify({"success": True, "project": project})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/push", methods=["POST"])
def push_project():
    """Push a previously generated (and possibly user-edited) project to GitHub."""
    data = request.get_json()
    project = data.get("project")

    if not GITHUB_USERNAME:
        return jsonify({"success": False, "error": "GITHUB_USERNAME not set in .env"}), 400

    try:
        repo_url = github_client.push_project(
            username=GITHUB_USERNAME,
            repo_name=project["project_name"],
            description=project["description"],
            readme_content=project["readme"],
            files=project["files"],
            private=False,
        )
        save_history({
            "project_name": project["project_name"],
            "display_name": project["display_name"],
            "category": project.get("category"),
            "topic": project.get("topic"),
            "repo_url": repo_url,
            "pushed_at": datetime.utcnow().isoformat(),
        })
        return jsonify({"success": True, "repo_url": repo_url})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/generate-profile-readme", methods=["POST"])
def generate_profile_readme():
    """Generate (and optionally push) a profile README based on actual repo history."""
    history = load_history()
    stats = github_client.get_profile_stats(GITHUB_USERNAME) if GITHUB_USERNAME else None

    from generators.profile_readme import build_profile_readme
    readme = build_profile_readme(GITHUB_USERNAME, stats, history)
    return jsonify({"success": True, "readme": readme})


@app.route("/api/push-profile-readme", methods=["POST"])
def push_profile_readme():
    data = request.get_json()
    readme = data.get("readme")
    try:
        url = github_client.update_profile_readme(GITHUB_USERNAME, readme)
        return jsonify({"success": True, "url": url})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=8888, host='127.0.0.1')
