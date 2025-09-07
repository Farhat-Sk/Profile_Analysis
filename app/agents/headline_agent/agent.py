# from app.agents.base_agent import BaseAgent
# from .prompt import HEADLINE_AGENT_PROMPT

# class HeadlineAgent(BaseAgent):
#     def __init__(self):
#         super().__init__("Headline", HEADLINE_AGENT_PROMPT)
from app.tools.tools import run_agent

def analyze_headline(text: str) -> dict:
    # Each agent can define its own "important" keywords
    required_keywords = ["developer", "engineer", "student"]  
    return run_agent("headline", text, required_keywords)
