"""
GitHub integration: create repos, push files, fetch profile stats.
Uses the GitHub REST API directly via requests.
All calls have explicit timeouts so the dashboard never hangs.
"""
import os
import base64
import requests

GITHUB_API = "https://api.github.com"
TIMEOUT = 8  # seconds for all GitHub API calls


def _headers():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN not set in environment (.env file)")
    return {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json",
    }


def get_authenticated_user():
    r = requests.get(f"{GITHUB_API}/user", headers=_headers(), timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def get_user_repos(username, per_page=100):
    r = requests.get(
        f"{GITHUB_API}/users/{username}/repos",
        headers=_headers(),
        params={"per_page": per_page, "sort": "created", "direction": "desc"},
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    return r.json()


def get_profile_stats(username):
    repos = get_user_repos(username)
    languages = {}
    total_stars = 0
    for repo in repos:
        lang = repo.get("language")
        if lang:
            languages[lang] = languages.get(lang, 0) + 1
        total_stars += repo.get("stargazers_count", 0)
    return {
        "public_repos": len(repos),
        "total_stars": total_stars,
        "languages": sorted(languages.items(), key=lambda x: -x[1])[:6],
        "recent_repos": repos[:6],
    }


def repo_exists(username, repo_name):
    r = requests.get(
        f"{GITHUB_API}/repos/{username}/{repo_name}",
        headers=_headers(),
        timeout=TIMEOUT,
    )
    return r.status_code == 200


def create_repo(repo_name, description, private=False):
    payload = {
        "name": repo_name,
        "description": description,
        "private": private,
        "auto_init": False,
    }
    r = requests.post(
        f"{GITHUB_API}/user/repos",
        headers=_headers(),
        json=payload,
        timeout=TIMEOUT,
    )
    if r.status_code != 201:
        raise RuntimeError(f"Failed to create repo: {r.status_code} {r.text}")
    return r.json()


def push_file(username, repo_name, path, content, message, branch="main"):
    url = f"{GITHUB_API}/repos/{username}/{repo_name}/contents/{path}"
    encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")
    payload = {"message": message, "content": encoded, "branch": branch}
    r = requests.put(url, headers=_headers(), json=payload, timeout=TIMEOUT)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"Failed to push {path}: {r.status_code} {r.text}")
    return r.json()


def push_project(username, repo_name, description, readme_content, files, private=False):
    create_repo(repo_name, description, private=private)
    push_file(username, repo_name, "README.md", readme_content, "Initial commit: project overview")
    for f in files:
        push_file(username, repo_name, f["path"], f["content"], f"Add {f['path']}")
    return f"https://github.com/{username}/{repo_name}"


def update_profile_readme(username, readme_content):
    repo_name = username
    if not repo_exists(username, repo_name):
        create_repo(repo_name, "Profile README", private=False)
    url = f"{GITHUB_API}/repos/{username}/{repo_name}/contents/README.md"
    r = requests.get(url, headers=_headers(), timeout=TIMEOUT)
    sha = r.json().get("sha") if r.status_code == 200 else None
    encoded = base64.b64encode(readme_content.encode("utf-8")).decode("utf-8")
    payload = {"message": "Update profile README", "content": encoded, "branch": "main"}
    if sha:
        payload["sha"] = sha
    r = requests.put(url, headers=_headers(), json=payload, timeout=TIMEOUT)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"Failed to update profile README: {r.status_code} {r.text}")
    return f"https://github.com/{username}/{repo_name}"
