# core/models.py
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base

class RoleEnum(enum.Enum):
    faculty = "faculty"
    student = "student"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    role = Column(Enum(RoleEnum))

    # Relationships
    classes = relationship("MakeUpClass", back_populates="faculty")
    attendance_records = relationship("MakeUpAttendance", back_populates="student")

class MakeUpClass(Base):
    __tablename__ = "makeup_classes"

    id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(Integer, ForeignKey("users.id"))
    subject = Column(String, index=True)
    scheduled_datetime = Column(DateTime)
    
    # Relationships
    faculty = relationship("User", back_populates="classes")
    remedial_code = relationship("RemedialCode", back_populates="makeup_class", uselist=False)
    attendance_records = relationship("MakeUpAttendance", back_populates="makeup_class")

class RemedialCode(Base):
    __tablename__ = "remedial_codes"

    id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("makeup_classes.id"), unique=True)
    code = Column(String, unique=True, index=True) # e.g., 'X7B9Q2'
    expires_at = Column(DateTime)

    # Relationships
    makeup_class = relationship("MakeUpClass", back_populates="remedial_code")

class MakeUpAttendance(Base):
    __tablename__ = "makeup_attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    class_id = Column(Integer, ForeignKey("makeup_classes.id"))
    marked_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    student = relationship("User", back_populates="attendance_records")
    makeup_class = relationship("MakeUpClass", back_populates="attendance_records")