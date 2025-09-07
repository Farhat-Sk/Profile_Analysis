from app.tools.tools import run_agent

def analyze_experience(text: str) -> dict:
    required_keywords = ["responsible", "developed", "implemented", "achieved"]
    return run_agent("experience", text, required_keywords)
