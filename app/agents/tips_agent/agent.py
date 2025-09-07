from app.tools.tools import run_agent

def analyze_tips(text: str) -> dict:
    # Tips agent might not need keywords, but we still pass an empty list
    return run_agent("tips", text, [])
