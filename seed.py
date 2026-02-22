# seed.py
from core.database import SessionLocal
from core.models import User, MakeUpClass, RoleEnum
from datetime import datetime, timedelta

def seed_data():
    db = SessionLocal()

    # Check if data already exists
    if db.query(User).first():
        print("Database already seeded!")
        return

    # 1. Create a Faculty Member
    faculty = User(name="Dr. Alan Turing", email="alan@university.edu", role=RoleEnum.faculty)
    db.add(faculty)
    
    # 2. Create a Student
    student = User(name="Bob Student", email="bob@student.edu", role=RoleEnum.student)
    db.add(student)
    
    db.commit()
    db.refresh(faculty)
    db.refresh(student)

    # 3. Create a Make-Up Class for the Faculty
    makeup_class = MakeUpClass(
        faculty_id=faculty.id,
        subject="IoT Security & IDS",
        scheduled_datetime=datetime.utcnow() + timedelta(days=1)
    )
    db.add(makeup_class)
    db.commit()
    db.refresh(makeup_class)

    print("✅ Database successfully seeded!")
    print(f"👉 Faculty ID: {faculty.id} | Name: {faculty.name}")
    print(f"👉 Student ID: {student.id} | Name: {student.name}")
    print(f"👉 Class ID: {makeup_class.id} | Subject: {makeup_class.subject}")

    db.close()

if __name__ == "__main__":
    seed_data()