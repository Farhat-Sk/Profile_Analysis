from app.tools.tools import run_agent

def analyze_summary(text: str) -> dict:
    required_keywords = ["experience", "skills", "passion", "team"]
    return run_agent("summary", text, required_keywords)
