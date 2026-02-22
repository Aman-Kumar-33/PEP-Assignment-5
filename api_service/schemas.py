# api_service/schemas.py
from pydantic import BaseModel
from datetime import datetime

# Request model for faculty generating a code
class CodeGenerateRequest(BaseModel):
    class_id: int
    duration_minutes: int = 15  # Default code validity is 15 minutes

# Response model for generated code
class CodeResponse(BaseModel):
    class_id: int
    code: str
    expires_at: datetime

# Request model for student marking attendance
class AttendanceMarkRequest(BaseModel):
    student_id: int
    code: str

# Standard status response
class StatusResponse(BaseModel):
    status: str
    message: str