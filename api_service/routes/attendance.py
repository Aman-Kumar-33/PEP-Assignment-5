# api_service/routes/attendance.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
import string

from core.database import get_db
from core import models
from api_service import schemas

router = APIRouter(prefix="/api/v1/attendance", tags=["Attendance"])

def generate_random_code(length=6):
    """Generates a random alphanumeric code."""
    characters = string.ascii_uppercase + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

@router.post("/generate-code", response_model=schemas.CodeResponse)
def generate_remedial_code(request: schemas.CodeGenerateRequest, db: Session = Depends(get_db)):
    # Check if class exists
    makeup_class = db.query(models.MakeUpClass).filter(models.MakeUpClass.id == request.class_id).first()
    if not makeup_class:
        raise HTTPException(status_code=404, detail="Make-up class not found")

    # Check if a code already exists for this class and remove it
    existing_code = db.query(models.RemedialCode).filter(models.RemedialCode.class_id == request.class_id).first()
    if existing_code:
        db.delete(existing_code)
        db.commit()

    # Generate new code
    new_code_str = generate_random_code()
    expiration_time = datetime.utcnow() + timedelta(minutes=request.duration_minutes)

    new_remedial_code = models.RemedialCode(
        class_id=request.class_id,
        code=new_code_str,
        expires_at=expiration_time
    )

    db.add(new_remedial_code)
    db.commit()
    db.refresh(new_remedial_code)

    return schemas.CodeResponse(
        class_id=new_remedial_code.class_id,
        code=new_remedial_code.code,
        expires_at=new_remedial_code.expires_at
    )

@router.post("/mark", response_model=schemas.StatusResponse)
def mark_attendance(request: schemas.AttendanceMarkRequest, db: Session = Depends(get_db)):
    # 1. Validate Code
    remedial_code = db.query(models.RemedialCode).filter(models.RemedialCode.code == request.code.upper()).first()
    if not remedial_code:
        raise HTTPException(status_code=400, detail="Invalid attendance code")

    # 2. Check Expiration
    if datetime.utcnow() > remedial_code.expires_at:
        raise HTTPException(status_code=400, detail="Attendance code has expired")

    # 3. Verify Student exists
    student = db.query(models.User).filter(
        models.User.id == request.student_id, 
        models.User.role == models.RoleEnum.student
    ).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # 4. Check if already marked
    existing_attendance = db.query(models.MakeUpAttendance).filter(
        models.MakeUpAttendance.student_id == request.student_id,
        models.MakeUpAttendance.class_id == remedial_code.class_id
    ).first()
    
    if existing_attendance:
        raise HTTPException(status_code=400, detail="Attendance already marked for this class")

    # 5. Record Attendance
    new_attendance = models.MakeUpAttendance(
        student_id=request.student_id,
        class_id=remedial_code.class_id,
        marked_at=datetime.utcnow()
    )
    db.add(new_attendance)
    db.commit()

    return schemas.StatusResponse(status="success", message="Attendance marked successfully")