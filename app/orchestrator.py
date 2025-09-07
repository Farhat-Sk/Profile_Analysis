# # from app.agents.basic_info_agent.agent import BasicInfoAgent
# from app.agents.headline_agent.agent import HeadlineAgent
# from app.agents.summary_agent.agent import SummaryAgent
# from app.agents.experience_agent.agent import ExperienceAgent
# from app.agents.skills_agent.agent import SkillsAgent
# from app.agents.Education_agent.agent import EducationAgent
# from app.agents.tips_agent.agent import TipsAgent

# class Orchestrator:
#     def __init__(self):
#         self.agents = [
#             HeadlineAgent(),
#             SummaryAgent(),
#             ExperienceAgent(),
#             SkillsAgent(),
#             EducationAgent(),
#             TipsAgent()
#         ]

#     def analyze(self, sections: dict) -> dict:
#         results = []
#         for agent in self.agents:
#             # TipsAgent should receive the *entire* profile text
#             if agent.section_name == "General Tips":
#                 text = "\n".join(sections.values())
#             else:
#                 key = agent.section_name.lower().replace(" ", "_")
#                 text = sections.get(key, "")
#             results.append(agent.run(text))
#         return {"analysis": results}
import logging
from typing import Dict, Any

# Import agents
from app.agents.summary_agent.agent import analyze_summary
from app.agents.headline_agent.agent import analyze_headline
from app.agents.experience_agent.agent import analyze_experience
from app.agents.Education_agent.agent import analyze_education
from app.agents.skills_agent.agent import analyze_skills
from app.agents.tips_agent.agent import analyze_tips

logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self):
        self.agents = {
            "headline": analyze_headline,
            "summary": analyze_summary,
            "experience": analyze_experience,
            "education": analyze_education,
            "skills": analyze_skills,
            "tips": analyze_tips,
        }

    def analyze(self, sections: Dict[str, str]) -> Dict[str, Any]:
        """Dispatch each section to its agent and return results"""
        results = {}

        for section, text in sections.items():
            if section in self.agents:
                logger.info(f"Running agent for {section}")
                try:
                    results[section] = self.agents[section](text)
                except Exception as e:
                    logger.error(f"Error running {section} agent: {e}")
                    results[section] = {"error": str(e)}
            else:
                logger.warning(f"No agent for section: {section}")

        return results
