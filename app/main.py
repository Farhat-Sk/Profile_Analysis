
# # import logging
# # from fastapi import FastAPI, UploadFile, File, HTTPException
# # from fastapi.middleware.cors import CORSMiddleware
# # from pydantic import BaseModel, Field
# # from typing import List, Dict, Any
# # from app.graph.linkedin_graph import linkedin_graph
# # import pdfplumber

# # from app.orchestrator import Orchestrator  # ✅ import orchestrator

# # # -------------------------------
# # # SETUP LOGGING
# # # -------------------------------
# # logging.basicConfig(
# #     level=logging.INFO,
# #     format="%(asctime)s - %(levelname)s - %(message)s"
# # )
# # logger = logging.getLogger(__name__)

# # app = FastAPI(title="LinkedIn Analyzer API")

# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=["*"],  # For dev, allow all. In prod, restrict to frontend domain
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )

# # # -------------------------------
# # # FORM MODEL
# # # -------------------------------
# # class ProfileIn(BaseModel):
# #     headline: str = ""
# #     summary: str = ""
# #     experiences: List[Dict[str, Any]] = Field(default_factory=list)
# #     skills: List[str] = Field(default_factory=list)
# #     education: List[Dict[str, str]] = Field(default_factory=list)
# #     projects: List[Dict[str, str]] = Field(default_factory=list)
# #     certifications: List[Dict[str, str]] = Field(default_factory=list)
# #     recommendations: List[str] = Field(default_factory=list)


# # # -------------------------------
# # # HELPER FUNCTIONS
# # # -------------------------------
# # def build_sections_from_pdf(text: str) -> dict:
# #     """Slice raw PDF text into LinkedIn-like sections"""
# #     logger.info("Building sections from PDF text")
# #     return {
# #         "headline": text.split("\n")[0] if text else "",
# #         "summary": text.split("Summary")[-1].split("Experience")[0] if "Summary" in text else "",
# #         "experience": text.split("Experience")[-1].split("Education")[0] if "Experience" in text else "",
# #         "skills": text.split("Top Skills")[-1].split("Certifications")[0] if "Top Skills" in text else "",
# #         "education": text.split("Education")[-1] if "Education" in text else "",
# #         "tips": ""  # optional section, could be static or from text
# #     }


# # def extract_text_from_pdf(file) -> str:
# #     """Extract all text from uploaded PDF"""
# #     text = ""
# #     try:
# #         with pdfplumber.open(file) as pdf:
# #             for i, page in enumerate(pdf.pages):
# #                 page_text = page.extract_text()
# #                 if page_text:
# #                     logger.info(f"Extracted text from page {i+1}")
# #                     text += page_text + "\n"
# #     except Exception as e:
# #         logger.error(f"PDF extraction failed: {e}")
# #         raise HTTPException(status_code=400, detail="Invalid or unreadable PDF file")
# #     return text


# # # -------------------------------
# # # ROUTES
# # # -------------------------------
# # @app.post("/upload-pdf")
# # async def upload_pdf(file: UploadFile = File(...)):
# #     """Handle LinkedIn PDF upload → run through agents"""
# #     logger.info(f"Received PDF file: {file.filename}")

# #     text = extract_text_from_pdf(file.file)
# #     sections = build_sections_from_pdf(text)

# #     orchestrator = Orchestrator()
# #     result = orchestrator.analyze(sections)

# #     return result


# # @app.post("/analyze")
# # async def analyze(profile: ProfileIn):
# #     """Handle form input → run through agents"""
# #     logger.info(f"Received form profile for analysis: {profile.headline}")

# #     sections = {
# #         "headline": profile.headline,
# #         "summary": profile.summary,
# #         "experience": "\n".join([exp.get("description", "") for exp in profile.experiences]),
# #         "skills": ", ".join(profile.skills),
# #         "education": "\n".join([edu.get("degree", "") for edu in profile.education]),
# #         "tips": ""  # optional
# #     }

# #     orchestrator = Orchestrator()
# #     result = orchestrator.analyze(sections)

# #     return result
# # main.py
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel, Field
# from typing import List, Dict
# import pdfplumber
# import logging

# from app.graph.linkedin_graph import linkedin_graph  # import your graph

# logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
# logger = logging.getLogger(__name__)

# app = FastAPI(title="LinkedIn Analyzer API")
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# class ProfileIn(BaseModel):
#     headline: str = ""
#     summary: str = ""
#     experiences: List[Dict[str, str]] = Field(default_factory=list)
#     skills: List[str] = Field(default_factory=list)
#     education: List[Dict[str, str]] = Field(default_factory=list)

# def build_sections_from_pdf(text: str) -> Dict[str, str]:
#     return {
#         "headline": text.split("\n")[0] if text else "",
#         "summary": text.split("Summary")[-1].split("Experience")[0] if "Summary" in text else "",
#         "experience": text.split("Experience")[-1].split("Education")[0] if "Experience" in text else "",
#         "skills": text.split("Top Skills")[-1].split("Certifications")[0] if "Top Skills" in text else "",
#         "education": text.split("Education")[-1] if "Education" in text else "",
#         "tips": ""
#     }

# def extract_text_from_pdf(file) -> str:
#     try:
#         text = ""
#         with pdfplumber.open(file) as pdf:
#             for page in pdf.pages:
#                 page_text = page.extract_text()
#                 if page_text:
#                     text += page_text + "\n"
#         return text
#     except Exception:
#         raise HTTPException(status_code=400, detail="Invalid PDF")

# # -------------------------------
# # API Endpoints using LangGraph
# # -------------------------------
# @app.post("/analyze")
# async def analyze(profile: ProfileIn):
#     results = {}
#     # Loop through sections and call the graph for each
#     for section, text in {
#         "headline": profile.headline,
#         "summary": profile.summary,
#         "experience": "\n".join([exp.get("description", "") for exp in profile.experiences]),
#         "skills": ", ".join(profile.skills),
#         "education": "\n".join([edu.get("degree", "") for edu in profile.education]),
#         "tips": ""
#     }.items():
#         state = {
#             "section": section,
#             "text": text,
#             "required_keywords": [],
#             "use_tools": True,
#             "messages": []
#         }
#         result_state = linkedin_graph.invoke(state)
#         results[section] = result_state["messages"][-1][section]  # extract output

#     return results


# @app.post("/upload-pdf")
# async def upload_pdf(file: UploadFile = File(...)):
#     text = extract_text_from_pdf(file.file)
#     sections = build_sections_from_pdf(text)
#     results = {}
#     for section, text in sections.items():
#         state = {
#             "section": section,
#             "text": text,
#             "required_keywords": [],
#             "use_tools": True,
#             "messages": []
#         }
#         result_state = linkedin_graph.invoke(state)
#         results[section] = result_state["messages"][-1][section]
#     return results
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import pdfplumber
import logging
from io import BytesIO

from app.graph.linkedin_graph import linkedin_graph  # import your graph

# -------------------------------
# LOGGING
# -------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# -------------------------------
# FASTAPI APP
# -------------------------------
app = FastAPI(title="LinkedIn Analyzer API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # TODO: restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# INPUT MODELS
# -------------------------------
class Experience(BaseModel):
    title: str = ""
    company: str = ""
    description: str = ""

class Education(BaseModel):
    degree: str = ""
    school: str = ""

class ProfileIn(BaseModel):
    headline: str = ""
    summary: str = ""
    experiences: List[Experience] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)

# -------------------------------
# HELPERS
# -------------------------------
def build_sections_from_pdf(text: str) -> Dict[str, str]:
    return {
        "headline": text.split("\n")[0] if text else "",
        "summary": text.split("Summary")[-1].split("Experience")[0] if "Summary" in text else "",
        "experience": text.split("Experience")[-1].split("Education")[0] if "Experience" in text else "",
        "skills": text.split("Top Skills")[-1].split("Certifications")[0] if "Top Skills" in text else "",
        "education": text.split("Education")[-1] if "Education" in text else "",
        "tips": ""
    }

def extract_text_from_pdf(file) -> str:
    try:
        text = ""
        with pdfplumber.open(BytesIO(file.read())) as pdf:
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    logger.info(f"Extracted text from page {i+1}")
                    text += page_text + "\n"
        return text
    except Exception as e:
        logger.error(f"PDF extraction failed: {e}")
        raise HTTPException(status_code=400, detail="Invalid or unreadable PDF file")
def analyze_sections(sections: Dict[str, str]) -> Dict[str, str]:
    """Run all sections through linkedin_graph"""
    results = {}
    for section, text in sections.items():
        state = {
            "section": section,
            "text": text,
            "required_keywords": [],
            "use_tools": True,
            "messages": []
        }
        result_state = linkedin_graph.invoke(state)

        # ✅ Extract standardized message
        last_message = result_state.get("messages", [])[-1] if result_state.get("messages") else {}
        if isinstance(last_message, dict):
            results[section] = last_message.get("content", "")
        else:
            results[section] = str(last_message)

    return results


# -------------------------------
# ROUTES
# -------------------------------
@app.post("/analyze")
async def analyze(profile: ProfileIn):
    sections = {
        "headline": profile.headline,
        "summary": profile.summary,
        "experience": "\n".join([exp.description for exp in profile.experiences]),
        "skills": ", ".join(profile.skills),
        "education": "\n".join([edu.degree for edu in profile.education]),
        "tips": ""
    }
    return analyze_sections(sections)

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    text = extract_text_from_pdf(file.file)
    sections = build_sections_from_pdf(text)
    return analyze_sections(sections)
