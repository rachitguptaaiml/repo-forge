"""
Project generation prompts for different categories.
Uses a delimiter-based format (not JSON-embedded code) because local models
like Llama 3.2 are unreliable at producing valid JSON when code with quotes,
newlines, and triple-quotes has to be embedded inside a JSON string.
"""

CATEGORY_TOPICS = {
    "python_ml": [
        "Customer churn prediction using scikit-learn",
        "Stock price trend analyzer with moving averages",
        "Sentiment analysis on product reviews (TF-IDF + Logistic Regression)",
        "House price predictor (regression) with feature engineering",
        "Image classification on a small dataset using a simple CNN",
        "Anomaly detection in time-series sensor data",
        "Customer segmentation using K-Means clustering",
        "Resume keyword extractor and matcher using NLP",
        "Credit card fraud detection with imbalanced data handling",
        "Movie recommendation system (collaborative filtering)",
    ],
    "web_dev": [
        "Personal expense tracker (Flask + SQLite + Chart.js)",
        "Markdown notes app with live preview",
        "URL shortener service with click analytics",
        "Habit tracker dashboard with streak visualization",
        "Job application tracker (Kanban-style board)",
        "Weather dashboard using a public API",
        "Recipe finder app with ingredient-based search",
        "Simple blog CMS with admin panel",
        "Real-time chat app using Flask-SocketIO",
        "Inventory management system for small shops",
    ],
    "sql_db": [
        "Library management system schema + query toolkit",
        "E-commerce database with sales analytics queries",
        "Employee management system with reporting views",
        "Hospital patient records system (normalized schema)",
        "Student result management system with SQL views",
        "Bank transaction system with fraud-flagging queries",
        "Movie rental database (like old Blockbuster) with analytics",
        "Restaurant order management with revenue dashboards",
        "University course registration system schema",
        "Sales CRM database with customer lifetime value queries",
    ],
}

# Delimiter-based format: much more reliable for local/small models than JSON.
SYSTEM_PROMPT = """You are a senior software engineer creating a polished, recruiter-impressive portfolio project for a computer science student preparing for campus placements in India.

Generate a COMPLETE, REALISTIC, WORKING mini-project. This must be genuinely functional code: proper structure, error handling where relevant, comments where useful, and a professional README.

CRITICAL: You must respond using EXACTLY this plain-text delimiter format. Do NOT use JSON. Do NOT use markdown code fences anywhere. Follow this structure precisely, including the exact delimiter lines:

===META===
project_name: kebab-case-repo-name
display_name: Human Readable Project Name
description: One-line description for GitHub repo description field, under 120 chars
tech_stack: Python, scikit-learn, pandas

===FILE: main.py===
<full raw file content here, no quotes around it, just the actual code>

===FILE: requirements.txt===
<full raw file content here>

===FILE: .gitignore===
<full raw file content here>

===README===
<full README.md content in markdown: project title, tech stack line, problem statement, features list, setup/run instructions, sample output section, and a short first-person "What I learned" section written as a student>

===END===

Rules:
- Code must be complete and runnable, not pseudocode
- Include realistic sample/synthetic data generation inline if the project needs data (no external downloads required)
- README must be genuinely well-written, not generic filler
- Keep total code reasonable: 100-300 lines across files
- Do NOT include placeholder comments like "// TODO: implement this" — everything must be implemented
- Use as many ===FILE: filename=== blocks as the project needs (2-5 files is typical)
- Do NOT wrap any section in markdown triple-backtick fences
- Follow the ===META===, ===FILE===, ===README===, ===END=== structure EXACTLY with those exact delimiter strings
"""


def build_user_prompt(category: str, topic: str) -> str:
    return f"""Create a {category.replace('_', ' ')} project on this topic: "{topic}"

Make it look like genuine, thoughtful student work for a GitHub portfolio aimed at placement recruiters. Follow the exact delimiter format specified. Do not use JSON, do not use markdown fences."""
