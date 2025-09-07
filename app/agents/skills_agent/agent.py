from app.tools.tools import run_agent

def analyze_skills(text: str) -> dict:
    required_keywords = ["python", "java", "sql", "machine learning", "communication"]
    return run_agent("skills", text, required_keywords)
