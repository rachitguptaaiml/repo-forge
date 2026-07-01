# Repo Forge 🔨

An AI-powered GitHub portfolio automation tool that generates complete, working projects and pushes them directly to GitHub — all from a single click.

## Features

- **AI Project Generation** — Uses a local LLM (Ollama/Llama 3.2) to generate real, runnable code + professional READMEs across three categories: Python/ML, Web Dev (Flask), and SQL/Database
- **One-Click Push** — Automatically creates a GitHub repo and pushes all generated files via the GitHub API
- **Preview Before Push** — Review the generated project, tech stack, and README before anything goes live
- **Duplicate Prevention** — Tracks generation history so the same topic is never repeated
- **Live GitHub Stats** — Dashboard shows your real public repo count, stars, and top languages
- **Profile README Generator** — Auto-generates a polished `username/username` profile README based on your actual pushed projects

## Tech Stack

- **Backend:** Python, Flask
- **AI:** Ollama (Llama 3.2) running locally via Docker
- **GitHub Integration:** GitHub REST API (via Personal Access Token)
- **Frontend:** Vanilla JS, CSS custom properties

## Setup

### Prerequisites
- Python 3.9+
- Docker Desktop with Ollama container running (`docker start ollama`)
- GitHub Personal Access Token (repo scope)

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/repo-forge
cd repo-forge
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your credentials:
```
GITHUB_TOKEN=ghp_your_token_here
GITHUB_USERNAME=your_github_username
```

### Run

```bash
python app.py
```

Open `http://127.0.0.1:8888` in your browser.

## How It Works

1. Select a project category (Python/ML, Web Dev, or SQL)
2. Click **Generate Project** — the local LLM writes complete code + README using a structured delimiter format
3. Preview the output before it touches GitHub
4. Click **Push to GitHub** — the app creates the repo and pushes all files via the GitHub API
5. Your portfolio grows automatically

## Project Structure

```
repo-forge/
├── app.py                      # Flask app + API routes
├── generators/
│   ├── ai_generator.py         # Ollama integration + response parser
│   ├── github_client.py        # GitHub REST API client
│   ├── project_prompts.py      # LLM prompts + topic bank
│   └── profile_readme.py       # Profile README builder
├── templates/
│   └── dashboard.html          # Single-page dashboard UI
├── .env.example
└── requirements.txt
```

## What I Built This For

Built this during my internship at ONGC to systematically grow my GitHub portfolio while preparing for campus placements. The tool uses a delimiter-based prompt format (not JSON) to reliably extract structured output from smaller local models.
