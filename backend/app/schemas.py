from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class ResumeUpload(BaseModel):
    user_id: int

class JobDescriptionCreate(BaseModel):
    user_id: int
    title: str
    company: Optional[str] = None
    raw_text: str

class AnalysisRequest(BaseModel):
    resume_id: int
    jd_id: int
    user_id: int

class SkillMatch(BaseModel):
    name: str
    proficiency: str
    years_experience: Optional[float] = None
    confidence: float

class MissingSkill(BaseModel):
    name: str
    category: str
    priority: str
    reason: str

class AnalysisResponse(BaseModel):
    match_id: int
    readiness_score: int
    matched_skills: List[SkillMatch]
    missing_skills: List[MissingSkill]
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]

class PlanRequest(BaseModel):
    match_id: int
    user_id: int
    time_available_per_week: int = 15
    target_date: Optional[str] = None

class TaskUpdate(BaseModel):
    task_id: int
    user_id: int
    status: str
    hours_spent: Optional[float] = None
    notes: Optional[str] = None