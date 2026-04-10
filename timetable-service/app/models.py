from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    FACULTY = "faculty"
    STUDENT = "student"

class Subject(BaseModel):
    id: str
    name: str
    duration_hours: int = 1
    required_rooms: List[str] = []

class Teacher(BaseModel):
    id: str
    name: str
    subjects: List[str] = []
    max_hours_per_day: int = 6

class Room(BaseModel):
    id: str
    name: str
    capacity: int = 30
    equipment: List[str] = []

class Student(BaseModel):
    id: str
    name: str
    subjects: List[str] = []

class TimeSlot(BaseModel):
    day: str
    start_time: str
    end_time: str

class ScheduledClass(BaseModel):
    id: str
    subject_id: str
    teacher_id: str
    room_id: str
    student_group_ids: List[str]
    day: str
    start_time: str
    end_time: str

class TimetableConfig(BaseModel):
    subjects_count: int
    teachers_count: int
    rooms_count: int
    students_count: int
    subjects: List[Subject] = []
    teachers: List[Teacher] = []
    rooms: List[Room] = []
    students: List[Student] = []
    time_slots: List[TimeSlot] = []

class Timetable(BaseModel):
    id: str
    name: str
    config: TimetableConfig
    scheduled_classes: List[ScheduledClass]
    created_at: datetime
    updated_at: datetime

class TimetableRequest(BaseModel):
    name: str
    config: TimetableConfig

class TimetableResponse(BaseModel):
    success: bool
    timetable: Optional[Timetable] = None
    message: str
    generation_time_ms: Optional[int] = None
