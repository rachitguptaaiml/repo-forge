"""
Calls a local Ollama model to generate a complete project (code + README)
based on a category and topic. Free, runs entirely on your own machine.

Uses a delimiter-based text format instead of JSON, since small local models
like Llama 3.2 are unreliable at escaping code correctly inside JSON strings.
"""
import os
import re
import random
import requests
from .project_prompts import CATEGORY_TOPICS, SYSTEM_PROMPT, build_user_prompt

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")


def pick_topic(category, used_topics):
    """Pick a topic not used before, falling back to random if all used."""
    topics = CATEGORY_TOPICS.get(category, [])
    fresh = [t for t in topics if t not in used_topics]
    pool = fresh if fresh else topics
    return random.choice(pool)


def _call_ollama(prompt):
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.6, "num_predict": 3000},
    }
    try:
        r = requests.post(OLLAMA_URL, json=payload, timeout=600)
    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Could not reach Ollama at localhost:11434. Make sure Docker Desktop is running "
            "and the ollama container is started (docker start ollama)."
        )
    if r.status_code != 200:
        raise RuntimeError(f"Ollama error {r.status_code}: {r.text}")
    return r.json().get("response", "").strip()


def _strip_fences(text):
    """Remove stray markdown code fences the model might add despite instructions."""
    text = re.sub(r"```[a-zA-Z]*\n", "", text)
    text = text.replace("```", "")
    return text


def _parse_delimited_response(raw):
    raw = _strip_fences(raw)

    meta_match = re.search(r"===META===\s*\n(.*?)(?=\n===FILE:|\n===README===)", raw, re.DOTALL)
    if not meta_match:
        raise RuntimeError(
            "Could not find ===META=== section in model response. "
            "Try Regenerate — local models occasionally skip the format."
        )

    meta_block = meta_match.group(1)
    meta = {}
    for line in meta_block.strip().splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()

    required_meta = ["project_name", "display_name", "description", "tech_stack"]
    missing = [k for k in required_meta if k not in meta or not meta[k]]
    if missing:
        raise RuntimeError(f"Missing required fields in META section: {missing}. Try Regenerate.")

    file_blocks = re.findall(
        r"===FILE:\s*(.+?)===\s*\n(.*?)(?=\n===FILE:|\n===README===)",
        raw,
        re.DOTALL,
    )
    files = [{"path": path.strip(), "content": content.strip()} for path, content in file_blocks]
    if not files:
        raise RuntimeError("No ===FILE:=== sections found in model response. Try Regenerate.")

    readme_match = re.search(r"===README===\s*\n(.*?)(?=\n===END===|\Z)", raw, re.DOTALL)
    if not readme_match:
        raise RuntimeError("Could not find ===README=== section in model response. Try Regenerate.")
    readme = readme_match.group(1).strip()

    return {
        "project_name": meta["project_name"],
        "display_name": meta["display_name"],
        "description": meta["description"],
        "tech_stack": [t.strip() for t in meta["tech_stack"].split(",") if t.strip()],
        "files": files,
        "readme": readme,
    }


def generate_project(category, topic):
    full_prompt = SYSTEM_PROMPT + "\n\n" + build_user_prompt(category, topic)
    raw = _call_ollama(full_prompt)

    try:
        return _parse_delimited_response(raw)
    except RuntimeError:
        # One automatic retry — local models occasionally drop a section on first try
        raw_retry = _call_ollama(full_prompt)
        return _parse_delimited_response(raw_retry)
