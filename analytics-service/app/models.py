from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class TeacherWorkload(BaseModel):
    teacher_id: str
    teacher_name: str
    total_hours: int
    daily_hours: Dict[str, int]
    subjects_taught: List[str]
    workload_percentage: float

class RoomUtilization(BaseModel):
    room_id: str
    room_name: str
    total_hours: int
    utilization_percentage: float
    subjects_scheduled: List[str]
    daily_usage: Dict[str, int]

class SubjectDistribution(BaseModel):
    subject_id: str
    subject_name: str
    total_hours: int
    teacher_count: int
    room_count: int
    student_count: int

class AnalyticsResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    message: str

class ChartData(BaseModel):
    labels: List[str]
    datasets: List[Dict[str, Any]]

class WorkloadAnalysis(BaseModel):
    teacher_workloads: List[TeacherWorkload]
    chart_data: ChartData
    total_teaching_hours: int
    average_workload: float

class RoomAnalysis(BaseModel):
    room_utilizations: List[RoomUtilization]
    chart_data: ChartData
    total_room_hours: int
    average_utilization: float
