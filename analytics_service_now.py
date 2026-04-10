import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import random

app = FastAPI(title="Analytics Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"message": "Analytics Service running", "port": 8882}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "analytics-service"}

@app.get("/workload/{timetable_id}")
async def analyze_workload(timetable_id: str):
    teacher_workloads = []
    for i in range(1, 11):
        teacher_workloads.append({
            "teacher_id": f"TEA{i:03d}",
            "teacher_name": f"Teacher {i}",
            "total_hours": random.randint(15, 25),
            "workload_percentage": random.uniform(40, 90)
        })
    
    return {
        "teacher_workloads": teacher_workloads,
        "chart_data": {
            "labels": [w["teacher_name"] for w in teacher_workloads],
            "datasets": [{
                "label": "Teaching Hours",
                "data": [w["total_hours"] for w in teacher_workloads],
                "backgroundColor": "rgba(54, 162, 235, 0.6)",
                "borderColor": "rgba(54, 162, 235, 1)",
                "borderWidth": 1
            }]
        },
        "total_teaching_hours": sum(w["total_hours"] for w in teacher_workloads),
        "average_workload": sum(w["total_hours"] for w in teacher_workloads) / len(teacher_workloads)
    }

@app.get("/room-utilization/{timetable_id}")
async def analyze_room_utilization(timetable_id: str):
    room_utilizations = []
    for i in range(1, 9):
        room_utilizations.append({
            "room_id": f"ROOM{i:03d}",
            "room_name": f"Room {i}",
            "total_hours": random.randint(20, 40),
            "utilization_percentage": random.uniform(50, 90)
        })
    
    return {
        "room_utilizations": room_utilizations,
        "chart_data": {
            "labels": [r["room_name"] for r in room_utilizations],
            "datasets": [{
                "label": "Room Usage Hours",
                "data": [r["total_hours"] for r in room_utilizations],
                "backgroundColor": [
                    f"rgba({random.randint(50, 255)}, {random.randint(50, 255)}, {random.randint(50, 255)}, 0.6)"
                    for _ in room_utilizations
                ],
                "borderColor": [
                    f"rgba({random.randint(50, 255)}, {random.randint(50, 255)}, {random.randint(50, 255)}, 1)"
                    for _ in room_utilizations
                ],
                "borderWidth": 1
            }]
        },
        "total_room_hours": sum(r["total_hours"] for r in room_utilizations),
        "average_utilization": sum(r["utilization_percentage"] for r in room_utilizations) / len(room_utilizations)
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.37", port=8882)
