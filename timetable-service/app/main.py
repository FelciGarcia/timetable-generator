from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import uuid
from datetime import datetime
import time

from models import Timetable, TimetableRequest, TimetableResponse, UserRole
from database import Database
from scheduler import TimetableScheduler
from auth import require_auth

app = FastAPI(
    title="Timetable Service",
    description="Microservice for timetable generation and management",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database and scheduler
db = Database()
scheduler = TimetableScheduler()

@app.get("/")
async def root():
    return {"message": "Timetable Service is running", "port": 8001}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "timetable-service"}

@app.post("/generate", response_model=TimetableResponse)
async def generate_timetable(
    request: TimetableRequest,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "admin"))
):
    """Generate a new timetable (admin only)"""
    start_time = time.time()
    
    try:
        # Generate timetable using scheduler
        scheduled_classes = scheduler.generate_timetable(request.config)
        
        # Create timetable object
        timetable = Timetable(
            id=str(uuid.uuid4()),
            name=request.name,
            config=request.config,
            scheduled_classes=scheduled_classes,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Save to database
        if db.save_timetable(timetable):
            generation_time = int((time.time() - start_time) * 1000)
            return TimetableResponse(
                success=True,
                timetable=timetable,
                message="Timetable generated successfully",
                generation_time_ms=generation_time
            )
        else:
            return TimetableResponse(
                success=False,
                message="Failed to save timetable to database"
            )
    
    except Exception as e:
        return TimetableResponse(
            success=False,
            message=f"Error generating timetable: {str(e)}"
        )

@app.get("/timetables", response_model=List[Timetable])
async def get_all_timetables(
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "student"))
):
    """Get all timetables (viewable by all authenticated users)"""
    try:
        timetables = db.get_all_timetables()
        return timetables
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving timetables: {str(e)}")

@app.get("/timetables/{timetable_id}", response_model=Timetable)
async def get_timetable(
    timetable_id: str,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "student"))
):
    """Get a specific timetable by ID"""
    try:
        timetable = db.get_timetable(timetable_id)
        if not timetable:
            raise HTTPException(status_code=404, detail="Timetable not found")
        return timetable
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving timetable: {str(e)}")

@app.delete("/timetables/{timetable_id}")
async def delete_timetable(
    timetable_id: str,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "admin"))
):
    """Delete a timetable (admin only)"""
    try:
        if db.delete_timetable(timetable_id):
            return {"message": "Timetable deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Timetable not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting timetable: {str(e)}")

@app.get("/timetables/{timetable_id}/export/csv")
async def export_timetable_csv(
    timetable_id: str,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "student"))
):
    """Export timetable as CSV"""
    try:
        timetable = db.get_timetable(timetable_id)
        if not timetable:
            raise HTTPException(status_code=404, detail="Timetable not found")
        
        # Generate CSV content
        csv_lines = ["Day,Start Time,End Time,Subject,Teacher,Room,Student Groups"]
        
        for cls in timetable.scheduled_classes:
            # Find subject, teacher, room names
            subject_name = next((s.name for s in timetable.config.subjects if s.id == cls.subject_id), "Unknown")
            teacher_name = next((t.name for t in timetable.config.teachers if t.id == cls.teacher_id), "Unknown")
            room_name = next((r.name for r in timetable.config.rooms if r.id == cls.room_id), "Unknown")
            student_groups = ",".join(cls.student_group_ids)
            
            csv_lines.append(f"{cls.day},{cls.start_time},{cls.end_time},{subject_name},{teacher_name},{room_name},{student_groups}")
        
        return {"csv_content": "\n".join(csv_lines), "filename": f"timetable_{timetable_id}.csv"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting timetable: {str(e)}")

@app.get("/statistics/{timetable_id}")
async def get_timetable_statistics(
    timetable_id: str,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "student"))
):
    """Get statistics for a specific timetable"""
    try:
        timetable = db.get_timetable(timetable_id)
        if not timetable:
            raise HTTPException(status_code=404, detail="Timetable not found")
        
        total_classes = len(timetable.scheduled_classes)
        
        # Calculate average free slots per student
        total_slots = len(timetable.config.time_slots)
        student_schedules = {}
        for cls in timetable.scheduled_classes:
            for student_id in cls.student_group_ids:
                if student_id not in student_schedules:
                    student_schedules[student_id] = set()
                student_schedules[student_id].add(f"{cls.day}_{cls.start_time}")
        
        avg_free_slots = 0
        if student_schedules:
            avg_free_slots = sum(total_slots - len(slots) for slots in student_schedules.values()) // len(student_schedules)
        
        # Calculate average classes per student
        avg_classes_per_student = 0
        if timetable.config.students:
            avg_classes_per_student = sum(len(slots) for slots in student_schedules.values()) // len(timetable.config.students)
        
        return {
            "total_classes": total_classes,
            "avg_free_slots_per_student": avg_free_slots,
            "avg_classes_per_student": avg_classes_per_student,
            "total_students": len(timetable.config.students),
            "total_teachers": len(timetable.config.teachers),
            "total_rooms": len(timetable.config.rooms),
            "total_subjects": len(timetable.config.subjects)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating statistics: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
