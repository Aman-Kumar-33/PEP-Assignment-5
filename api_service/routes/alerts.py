from fastapi import APIRouter, BackgroundTasks, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from core.database import get_db, SessionLocal
from core import models

router = APIRouter(prefix="/api/v1/alerts", tags=["Alerts"])

# --- Mock Email Function ---
def send_email_alert(recipient_email: str, subject: str, body: str):
    """Replace this with actual SMTP or an email API like Resend/SendGrid"""
    print(f"📧 [EMAIL SENT TO {recipient_email}] | Subject: {subject} | Body: {body}")

# --- 1. Immediate Alert Endpoint ---
class ClassAlertRequest(BaseModel):
    class_id: int

@router.post("/new-class")
def alert_new_class(request: ClassAlertRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Triggered by Flask right after a class is saved"""
    makeup_class = db.query(models.MakeUpClass).filter(models.MakeUpClass.id == request.class_id).first()
    
    if makeup_class:
        # Fetch all students (in a real app, fetch students enrolled in this specific subject)
        students = db.query(models.User).filter(models.User.role == "student").all()
        
        for student in students:
            # Add the email sending to FastAPI's background thread
            background_tasks.add_task(
                send_email_alert,
                student.email,
                "New Make-Up Class Scheduled",
                f"A make-up class for {makeup_class.subject} has been scheduled for {makeup_class.scheduled_datetime}."
            )
            
    return {"status": "Alerts queued"}

# --- 2. Scheduled Reminder Logic ---
def check_upcoming_classes_and_remind():
    """Runs automatically every X minutes via APScheduler"""
    db = SessionLocal()
    now = datetime.utcnow()
    one_hour_from_now = now + timedelta(hours=1)
    
    # Find classes starting exactly within the next hour that haven't sent alerts yet
    upcoming_classes = db.query(models.MakeUpClass).filter(
        models.MakeUpClass.scheduled_datetime > now,
        models.MakeUpClass.scheduled_datetime <= one_hour_from_now
    ).all()

    for c in upcoming_classes:
        # In a real system, you'd add a boolean flag `reminder_sent` to the MakeUpClass table 
        # so you don't send duplicates.
        print(f"⏰ [SYSTEM] Sending 1-hour reminders for class: {c.subject}")
        # Fetch students and trigger send_email_alert() here
        
    db.close()