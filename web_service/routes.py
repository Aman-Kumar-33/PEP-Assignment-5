# web_service/routes.py
import requests
from flask import Blueprint, render_template, request, redirect, url_for, flash
from datetime import datetime, timedelta

from core.database import SessionLocal
from core.models import MakeUpClass, RemedialCode

faculty_bp = Blueprint('faculty', __name__)

# Simulating a logged-in faculty member
CURRENT_FACULTY_ID = 1

@faculty_bp.route("/")
def index():
    return redirect(url_for('faculty.dashboard'))

@faculty_bp.route("/dashboard")
def dashboard():
    db = SessionLocal()
    # Fetch all make-up classes for the logged-in faculty
    classes = db.query(MakeUpClass).filter(MakeUpClass.faculty_id == CURRENT_FACULTY_ID).all()
    
    # Bundle class info with active codes if they exist
    class_data = []
    for c in classes:
        code = db.query(RemedialCode).filter(RemedialCode.class_id == c.id).first()
        is_active = code and code.expires_at > datetime.utcnow()
        class_data.append({
            "id": c.id,
            "subject": c.subject,
            "scheduled_datetime": c.scheduled_datetime.strftime("%Y-%m-%d %H:%M"),
            "active_code": code.code if is_active else None
        })
        
    db.close()
    return render_template("faculty_dashboard.html", classes=class_data)

@faculty_bp.route("/schedule", methods=["POST"])
def schedule_class():
    db = SessionLocal()
    subject = request.form.get("subject")
    date_str = request.form.get("scheduled_datetime") # HTML5 datetime-local format
    
    try:
        scheduled_datetime = datetime.strptime(date_str, "%Y-%m-%dT%H:%M")
        
        # --- SMART SCHEDULING: Check for conflicts within a 2-hour window ---
        end_time_estimate = scheduled_datetime + timedelta(hours=2)
        conflict = db.query(MakeUpClass).filter(
            MakeUpClass.faculty_id == CURRENT_FACULTY_ID,
            MakeUpClass.scheduled_datetime >= scheduled_datetime,
            MakeUpClass.scheduled_datetime < end_time_estimate
        ).first()

        if conflict:
            flash(f"Conflict detected! You already have '{conflict.subject}' scheduled near this time.", "error")
            db.close()
            return redirect(url_for('faculty.dashboard'))

        # If no conflict, create the new class
        new_class = MakeUpClass(
            faculty_id=CURRENT_FACULTY_ID,
            subject=subject,
            scheduled_datetime=scheduled_datetime
        )
        db.add(new_class)
        db.commit()
        db.refresh(new_class)
        
        # --- ALERT AUTOMATION: Trigger FastAPI to send background emails ---
        try:
            # We use the requests library to tell our FastAPI microservice about the new class
            requests.post(
                "http://localhost:8000/api/v1/alerts/new-class", 
                json={"class_id": new_class.id},
                timeout=5 # Don't hang the Flask app if FastAPI is slow/down
            )
        except requests.exceptions.RequestException as e:
            print(f"Warning: Could not trigger FastAPI alert service: {e}")
            # We don't fail the whole request just because alerts failed
            flash("Class scheduled, but alert notifications are currently unavailable.", "error")
        else:
            flash("Make-up class scheduled successfully and students alerted!", "success")

    except ValueError:
        flash("Invalid date format provided.", "error")
    except Exception as e:
        flash(f"Error scheduling class: {str(e)}", "error")
    finally:
        db.close()
        
    return redirect(url_for('faculty.dashboard'))

@faculty_bp.route("/student")
def student_portal():
    # Renders the student attendance check-in page
    return render_template("student_checkin.html")