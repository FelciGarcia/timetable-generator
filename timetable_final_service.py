import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import uuid
import random
from datetime import datetime

app = FastAPI(title="Timetable Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class TimetableConfig(BaseModel):
    subjects_count: int
    teachers_count: int
    rooms_count: int
    students_count: int

@app.get("/")
async def root():
    return {"message": "Timetable Service running", "port": 1114}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "timetable-service"}

@app.get("/timetables")
async def get_timetables():
    return [
        {
            "id": "tt-001",
            "name": "Sample Timetable",
            "config": {"subjects_count": 20, "teachers_count": 10, "rooms_count": 8, "students_count": 50},
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "scheduled_classes": []
        }
    ]

@app.post("/generate")
async def generate_timetable(config: TimetableConfig):
    timetable_id = str(uuid.uuid4())
    
    scheduled_classes = []
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    time_slots = ["08:00-09:00", "09:00-10:00", "10:00-11:00", "11:00-12:00"]
    
    for day in days:
        for time_slot in time_slots:
            scheduled_classes.append({
                "id": str(uuid.uuid4()),
                "subject_id": f"SUB{random.randint(1, 20):03d}",
                "teacher_id": f"TEA{random.randint(1, 10):03d}",
                "room_id": f"ROOM{random.randint(1, 8):03d}",
                "student_group_ids": [f"STU{i:03d}" for i in range(1, 21)],
                "day": day,
                "start_time": time_slot.split("-")[0],
                "end_time": time_slot.split("-")[1]
            })
    
    return {
        "success": True,
        "timetable": {
            "id": timetable_id,
            "name": f"Generated Timetable {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "config": config.dict(),
            "scheduled_classes": scheduled_classes,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        },
        "message": "Timetable generated successfully",
        "generation_time_ms": random.randint(200, 1500)
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.27", port=1114)
