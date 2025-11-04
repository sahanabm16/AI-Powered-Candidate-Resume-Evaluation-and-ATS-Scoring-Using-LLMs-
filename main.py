from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import shutil, os
from app.utils.nlp_utils import embed_text, semantic_score
from app.utils.skill_extractor import extract_skills
from app.utils.file_checks import pdf_format_checks, docx_format_checks

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploaded_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class JDUploadResponse(BaseModel):
    jd_id: str

class ResumeUploadResponse(BaseModel):
    resume_id: str

class ScoreDetail(BaseModel):
    resume_id: str
    final_score: float
    details: dict

@app.post("/upload_jd/", response_model=JDUploadResponse)
async def upload_jd(title: str = Form(...), jd_file: UploadFile = File(...)):
    save_path = os.path.join(UPLOAD_DIR, jd_file.filename)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(jd_file.file, buffer)
    # TODO: parse JD, extract skills, save embedding
    jd_id = "jd_" + os.path.splitext(jd_file.filename)[0]
    return JDUploadResponse(jd_id=jd_id)

@app.post("/upload_resume/", response_model=ResumeUploadResponse)
async def upload_resume(candidate_name: str = Form(...), resume_file: UploadFile = File(...)):
    save_path = os.path.join(UPLOAD_DIR, resume_file.filename)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(resume_file.file, buffer)
    # TODO: parse resume, save embedding, skills
    resume_id = "res_" + os.path.splitext(resume_file.filename)[0]
    return ResumeUploadResponse(resume_id=resume_id)

@app.post("/score/", response_model=dict)
async def score(jd_id: str, resume_ids: list[str]):
    # Example stub – replace with DB-based retrieval and real scoring
    results = []
    for rid in resume_ids:
        details = {
            "semantic_score": 87,
            "skill_coverage": 92,
            "formatting_issues": [],
            "final_score": 88,
            "keyword_density": {"python": 0.03, "aws": 0.01},
            "matched_skills": ["python", "aws"]
        }
        results.append({"resume_id": rid, "final_score": details["final_score"], "details": details})
    return {"results": results}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
