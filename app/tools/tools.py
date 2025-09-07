from groq import Groq
import os,re
from dotenv import load_dotenv
import json
from typing import List, Dict
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

def score_tool(text: str, section: str = "") -> int:
    """
    Evaluate LinkedIn profile section and return a single score (1-10).
    """
    if not text.strip():
        return 1  # empty section gets minimal score

    prompt = f"""
You are an expert LinkedIn career coach. Evaluate this {section} section:

"{text}"

Assess all aspects including:
- Professional tone
- Clarity and readability
- Use of keywords/action verbs
- Achievements and measurable impact
- Overall impression

Respond ONLY with a single integer score from 1 to 10.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",  # or any model available in your Groq account
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        # Get the model output as text
        output_text = response.choices[0].message.content.strip()

        # Convert to integer safely
        score = int(output_text)
        # Clamp to 1-10 just in case
        return max(1, min(score, 10))

    except Exception:
        # Fallback score if something goes wrong
        return 5
def suggestions_tool(text: str, section: str) -> List[str]:
    """
    Generate bullet-point suggestions for a LinkedIn profile section.
    Returns a list of short improvement tips.
    """
    if not text.strip():
        return [f"Your {section} section is empty. Add content to make it stronger."]

    prompt = f"""
You are an expert LinkedIn career coach. 
Evaluate the following {section} section:

"{text}"

Give **3-5 short bullet-point suggestions** to improve it.
Respond ONLY with a JSON array of strings. Example:
["Tip 1", "Tip 2", "Tip 3"]
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )

        output_text = response.choices[0].message.content.strip()
        suggestions = json.loads(output_text)
        return suggestions

    except Exception:
        # Fallback if AI fails
        return [f"Consider revising your {section} section to improve clarity and professionalism."]

def keywords_tool(text: str, section: str, top_keywords: List[str] = None) -> Dict:
    """
    Analyzes keywords in a LinkedIn profile section.
    Returns:
    - keyword_counts: dict of keyword -> occurrence count
    - missing_keywords: list of important keywords not present
    """
    text_lower = text.lower()
    
    # Step 1: Determine important keywords for this section
    if top_keywords is None:
        prompt = f"""
You are an expert LinkedIn coach. Given a {section} section, suggest 5-10 important keywords that should ideally appear.
Respond ONLY with a JSON array of keywords. Example: ["Python", "API", "Teamwork"]
Section text:
"{text}"
"""
        try:
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            output_text = response.choices[0].message.content.strip()
            top_keywords = json.loads(output_text)
        except Exception:
            top_keywords = []

    # Step 2: Count occurrences and find missing keywords
    keyword_counts = {}
    missing_keywords = []
    for kw in top_keywords:
        count = len(re.findall(rf'\b{re.escape(kw.lower())}\b', text_lower))
        keyword_counts[kw] = count
        if count == 0:
            missing_keywords.append(kw)
    
    return {
        "keyword_counts": keyword_counts,
        "missing_keywords": missing_keywords
    }
from typing import List

def tips_tool(section: str) -> List[str]:
    """
    Returns section-specific tips for improving a LinkedIn profile section.
    """
    tips_dict = {
        "headline": [
            "Keep it concise and impactful (max 120 characters).",
            "Include 2-3 keywords relevant to your target roles.",
            "Avoid generic terms like 'Hardworking' or 'Experienced'.",
            "Highlight your value proposition or specialization."
        ],
        "summary": [
            "Write in first person and tell your professional story.",
            "Start with a strong opening sentence to grab attention.",
            "Include key achievements, skills, and impact metrics.",
            "Keep paragraphs short and easy to read.",
            "End with a call-to-action (e.g., open to networking or opportunities)."
        ],
        "experience": [
            "Use action verbs to describe your responsibilities.",
            "Quantify achievements with numbers or percentages.",
            "Focus on impact rather than tasks.",
            "List relevant technologies, tools, or methodologies used.",
            "Keep bullet points concise and readable."
        ],
        "education": [
            "Include degree, field of study, and institution.",
            "Add relevant honors, awards, or extracurriculars.",
            "Mention projects or research if applicable.",
            "Include certifications or special training linked to your career goals."
        ],
        "skills": [
            "List 10–15 skills most relevant to your target roles.",
            "Include both hard skills (technical) and soft skills.",
            "Prioritize skills that are in-demand for your industry.",
            "Update skills regularly based on your current expertise."
        ],
        "certifications": [
            "Include name, issuing organization, and date.",
            "Only list certifications relevant to your career goals.",
            "Provide links or credential IDs if available."
        ],
        "tips": [
            "Update your profile regularly to reflect new achievements.",
            "Engage with content in your industry to increase visibility.",
            "Request recommendations from colleagues or managers.",
            "Ensure profile photo and background image are professional."
        ]
    }

    return tips_dict.get(section.lower(), ["No tips available for this section."])


def run_agent(section: str, text: str, required_keywords: List[str] = []) -> Dict:
    return {
        "score": score_tool(text, section),
        "suggestions": suggestions_tool(text, section),
        "missing_keywords": keywords_tool(text, section),
        "tips": tips_tool(section)
    }