"""Builds a polished GitHub profile README from real stats and project history."""


def build_profile_readme(username, stats, history):
    top_languages = stats["languages"] if stats else []
    recent = history[:5]

    lang_lines = "\n".join(
        f"- **{lang}** — {count} project{'s' if count != 1 else ''}"
        for lang, count in top_languages
    ) or "- Building up my language stats — check back soon!"

    project_lines = "\n".join(
        f"- [{h['display_name']}]({h['repo_url']}) — {h.get('topic', '')}"
        for h in recent
    ) or "- Projects coming soon."

    readme = f"""# Hi, I'm {username} 👋

I'm a student focused on backend engineering, machine learning, and data systems — currently building hands-on projects while preparing for placements.

## 🛠️ What I work with

{lang_lines}

## 🚀 Recent Projects

{project_lines}

## 📈 Currently

- Practicing DSA in Java for placement interviews
- Working on real-world ML and backend projects
- Always learning something new in systems and data

## 📫 Reach me

Feel free to connect — open to internship and full-time opportunities.

---
*This README updates as I ship new projects.*
"""
    return readme
