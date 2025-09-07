from app.tools.tools import run_agent

def analyze_education(text: str) -> dict:
    required_keywords = ["bachelor", "master", "university", "degree"]
    return run_agent("education", text, required_keywords)
