from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import shutil
import os
from typing import List

from . import models, schemas
from .database import engine, get_db
from .services.parser import DocumentParser
from .services.matcher import SkillMatcher
from .services.planner import LearningPlanner

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Job Readiness Copilot API", version="1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize services
parser = DocumentParser()
matcher = SkillMatcher()
planner = LearningPlanner()

# ============= ENDPOINTS =============

@app.get("/")
def read_root():
    return {"message": "Job Readiness Copilot API", "version": "1.0", "status": "running"}

@app.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...),
    user_id: int = 1,
    db: Session = Depends(get_db)
):
    """Upload and parse resume"""
    
    # Save file
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Extract text
    try:
        if file.filename.lower().endswith('.pdf'):
            text = parser.extract_text_from_pdf(file_path)
        elif file.filename.lower().endswith('.docx'):
            text = parser.extract_text_from_docx(file_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use PDF or DOCX.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
    
    if not text or len(text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Could not extract meaningful text from file")
    
    # Parse resume
    parsed_data = parser.parse_resume(text)
    
    # Save to database
    resume = models.Resume(
        user_id=user_id,
        filename=file.filename,
        raw_text=text,
        parsed_data=parsed_data
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    
    return {
        "resume_id": resume.id,
        "filename": file.filename,
        "parsed_data": parsed_data
    }

@app.post("/upload-jd")
async def upload_job_description(
    jd: schemas.JobDescriptionCreate,
    db: Session = Depends(get_db)
):
    """Upload and parse job description"""
    
    if not jd.raw_text or len(jd.raw_text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Job description text is too short")
    
    parsed_data = parser.parse_job_description(jd.raw_text)
    
    job_desc = models.JobDescription(
        user_id=jd.user_id,
        title=jd.title,
        company=jd.company,
        raw_text=jd.raw_text,
        parsed_data=parsed_data
    )
    db.add(job_desc)
    db.commit()
    db.refresh(job_desc)
    
    return {
        "jd_id": job_desc.id,
        "title": jd.title,
        "parsed_data": parsed_data
    }

@app.post("/analyze")
async def analyze_match(
    request: schemas.AnalysisRequest,
    db: Session = Depends(get_db)
):
    """Analyze resume vs JD match"""
    
    resume = db.query(models.Resume).filter(models.Resume.id == request.resume_id).first()
    jd = db.query(models.JobDescription).filter(models.JobDescription.id == request.jd_id).first()
    
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")
    
    # Perform analysis
    analysis = matcher.generate_analysis(resume.parsed_data, jd.parsed_data)
    
    # Save match
    match = models.Match(
        user_id=request.user_id,
        resume_id=request.resume_id,
        jd_id=request.jd_id,
        readiness_score=analysis["readiness_score"],
        analysis_data=analysis
    )
    db.add(match)
    db.commit()
    db.refresh(match)
    
    return {
        "match_id": match.id,
        **analysis
    }

@app.post("/plan")
async def generate_plan(
    request: schemas.PlanRequest,
    db: Session = Depends(get_db)
):
    """Generate learning plan"""
    
    match = db.query(models.Match).filter(models.Match.id == request.match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    analysis = match.analysis_data
    jd = match.job_description
    
    # Extract skills
    matched_skills = [s["name"] for s in analysis.get("matched_skills", [])]
    missing_skills = analysis.get("missing_skills", [])
    
    # Generate plan
    plan_data = planner.generate_learning_plan(
        missing_skills=missing_skills,
        matched_skills=matched_skills,
        target_role=jd.title,
        hours_per_week=request.time_available_per_week
    )
    
    # Save plan
    learning_plan = models.LearningPlan(
        match_id=request.match_id,
        plan_data=plan_data
    )
    db.add(learning_plan)
    db.commit()
    db.refresh(learning_plan)
    
    # Create tasks from plan
    for week_tasks in plan_data.get("weekly_tasks", [])[:4]:
        week = week_tasks.get("week", 1)
        for task_data in week_tasks.get("tasks", []):
            task = models.Task(
                plan_id=learning_plan.id,
                title=task_data.get("title", "Untitled Task"),
                description=task_data.get("description", ""),
                category=task_data.get("category", "skill_building"),
                skill_tag=task_data.get("skill_tag", ""),
                estimated_hours=task_data.get("estimated_hours", 5),
                priority=task_data.get("priority", 1),
                order_index=week
            )
            db.add(task)
    
    db.commit()
    
    return {
        "plan_id": learning_plan.id,
        **plan_data
    }

@app.get("/tasks/{plan_id}")
async def get_tasks(plan_id: int, db: Session = Depends(get_db)):
    """Get all tasks for a learning plan"""
    
    plan = db.query(models.LearningPlan).filter(models.LearningPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Learning plan not found")
    
    tasks = db.query(models.Task).filter(models.Task.plan_id == plan_id).order_by(models.Task.order_index).all()
    
    tasks_by_status = {
        "todo": [],
        "in_progress": [],
        "done": []
    }
    
    for task in tasks:
        task_dict = {
            "task_id": task.id,
            "title": task.title,
            "description": task.description,
            "category": task.category,
            "skill_tag": task.skill_tag,
            "priority": task.priority,
            "estimated_hours": task.estimated_hours,
            "status": task.status
        }
        tasks_by_status[task.status].append(task_dict)
    
    return {
        "plan_id": plan_id,
        "total_tasks": len(tasks),
        "tasks_by_status": tasks_by_status
    }

@app.put("/update-task")
async def update_task(
    update: schemas.TaskUpdate,
    db: Session = Depends(get_db)
):
    """Update task status"""
    
    task = db.query(models.Task).filter(models.Task.id == update.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task.status = update.status
    if update.status == "done":
        from datetime import datetime
        task.completed_at = datetime.utcnow()
    
    db.commit()
    
    # Recalculate readiness
    plan = task.plan
    completed_tasks = db.query(models.Task).filter(
        models.Task.plan_id == plan.id,
        models.Task.status == "done"
    ).count()
    
    match = plan.match
    old_score = match.readiness_score
    new_score = min(old_score + 2, 100)
    match.readiness_score = new_score
    db.commit()
    
    return {
        "success": True,
        "task_id": task.id,
        "new_status": task.status,
        "readiness_score_updated": {
            "previous": old_score,
            "current": new_score,
            "change": f"+{new_score - old_score}"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)