import os
import logging
import requests
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

GROQ_API_KEY = os.getenv("API_KEY")
GROQ_API_URL = "https://api.groq.ai/v1/engines/text-generation/completions"  # Groq text generation endpoint

class BaseAgent:
    def __init__(self, section_name: str, prompt_template: str):
        self.section_name = section_name
        self.prompt_template = prompt_template
        logger.info(f"BaseAgent initialized for section: {self.section_name}")

    def run(self, section_text: str) -> dict:
        if not section_text.strip():
            return {"section": self.section_name, "analysis": "Section empty."}

        prompt = self.prompt_template.format(text=section_text)
        full_prompt = f"You are an expert LinkedIn profile reviewer.\n{prompt}"
        logger.info(f"Calling Groq API for section: {self.section_name}")

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "prompt": full_prompt,
            "max_tokens": 300,
            "temperature": 0.3,
            "top_p": 0.9,
            "n": 1
        }

        response = requests.post(GROQ_API_URL, headers=headers, json=payload)

        if response.status_code != 200:
            logger.error(f"Groq API error: {response.text}")
            return {"section": self.section_name, "analysis": "Error generating analysis."}

        # Extract generated text
        try:
            generated_text = response.json()["choices"][0]["text"].strip()
        except (KeyError, IndexError):
            generated_text = "Error parsing response from Groq API."

        logger.info(f"Analysis complete for section: {self.section_name}")
        return {"section": self.section_name, "analysis": generated_text}

# Example of using multiple agents and collecting responses
if __name__ == "__main__":
    sections = [
        {"name": "Summary", "text": "I am a software engineer with 3 years experience."},
        {"name": "Experience", "text": "Worked at ABC Corp and improved API performance by 20%."}
    ]
    prompt_template = "{text}\nPlease provide a detailed review of this section."

    all_responses = []
    for sec in sections:
        agent = BaseAgent(sec["name"], prompt_template)
        result = agent.run(sec["text"])
        all_responses.append(result)

    print(all_responses)
