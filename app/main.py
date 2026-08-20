import os
from fastapi import FastAPI, Depends, Form, UploadFile, File, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.database import Base, engine, get_db
from app.models import Person, AudioSubmission
from app.services.matching import normalize_name, normalize_phone, determine_match
from app.services.audio import save_upload_file, extract_audio_metadata

# Ensure tables exist (in case not run via ingest script)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ConsultBae Audio App")

# Create templates and static directories if not exists
os.makedirs("app/templates", exist_ok=True)
os.makedirs("app/static", exist_ok=True)
os.makedirs("audio/uploads", exist_ok=True)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.mount("/audio", StaticFiles(directory="audio"), name="audio")

templates = Jinja2Templates(directory="app/templates")

class PersonCheckRequest(BaseModel):
    name: Optional[str] = ""
    email: Optional[str] = ""
    phone: Optional[str] = ""

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})

@app.post("/submit")
async def submit_audio(
    request: Request,
    name: str = Form(...),
    phone: str = Form(...),
    audio_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Normalize worker input
    norm_name = normalize_name(name)
    norm_phone = normalize_phone(phone)
    
    if not norm_name or not norm_phone:
        raise HTTPException(status_code=400, detail="Name and Phone are required.")
    
    if not audio_file.filename:
        raise HTTPException(status_code=400, detail="Audio file is required.")

    # 2. Store file
    try:
        file_path = save_upload_file(audio_file)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save audio: {str(e)}")
        
    # 3. Extract Metadata
    metadata = extract_audio_metadata(file_path)
    
    if metadata.get("duration_seconds") is None:
        # Handle extraction failure gracefully, maybe delete the bad file
        if os.path.exists(file_path):
            os.remove(file_path)
        return templates.TemplateResponse(
            request=request, 
            name="index.html", 
            context={
                "error_message": "This format is not allowed. Please upload a .wav file."
            }
        )

    # 4. Resolve Person
    current_entity = {'name': norm_name, 'phone': norm_phone, 'email': ''}
    existing_persons = db.query(Person).all()
    
    match_found = None
    for ep in existing_persons:
        ep_dict = {
            'name': normalize_name(ep.name),
            'email': '', # email not provided in form
            'phone': normalize_phone(ep.phone)
        }
        if determine_match(current_entity, ep_dict):
            match_found = ep
            break
            
    if match_found:
        person_id = match_found.id
        # Update name if previously unknown
        if not match_found.name and norm_name:
            match_found.name = norm_name
            db.commit()
    else:
        new_person = Person(name=name, phone=norm_phone)
        db.add(new_person)
        db.commit()
        db.refresh(new_person)
        person_id = new_person.id
        
    # 5. Store Submission
    submission = AudioSubmission(
        person_id=person_id,
        file_path=file_path,
        original_filename=audio_file.filename,
        duration_seconds=metadata["duration_seconds"],
        sample_rate_khz=metadata["sample_rate_khz"],
        bitrate_kbps=metadata["bitrate_kbps"],
        loudness_db=metadata["loudness_db"],
        quality_score=metadata["quality_score"]
    )
    db.add(submission)
    db.commit()

    return RedirectResponse(url="/submissions", status_code=303)

@app.get("/submissions", response_class=HTMLResponse)
async def list_submissions(request: Request, db: Session = Depends(get_db)):
    submissions = db.query(AudioSubmission).order_by(AudioSubmission.created_at.desc()).all()
    return templates.TemplateResponse(request=request, name="submissions.html", context={"submissions": submissions})

@app.post("/api/check-duplicate")
async def check_duplicate(payload: PersonCheckRequest, db: Session = Depends(get_db)):
    norm_name = normalize_name(payload.name) if payload.name else ""
    norm_phone = normalize_phone(payload.phone) if payload.phone else ""
    norm_email = normalize_email(payload.email) if payload.email else ""
    
    if not norm_name and not norm_phone and not norm_email:
        return {"is_duplicate": False, "message": "No identifiable fields provided."}
        
    current_entity = {'name': norm_name, 'phone': norm_phone, 'email': norm_email}
    existing_persons = db.query(Person).all()
    
    for ep in existing_persons:
        ep_dict = {
            'name': normalize_name(ep.name),
            'email': normalize_email(ep.email),
            'phone': normalize_phone(ep.phone)
        }
        if determine_match(current_entity, ep_dict):
            return {
                "is_duplicate": True, 
                "person_id": ep.id, 
                "matched_name": ep.name,
                "message": f"Duplicate found: ID {ep.id} ({ep.name})"
            }
            
    return {"is_duplicate": False, "message": "No duplicates found."}
