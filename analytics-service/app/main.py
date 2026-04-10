from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
import requests
from collections import defaultdict, Counter
import base64
import io
import matplotlib.pyplot as plt
import seaborn as sns

from models import (
    TeacherWorkload, RoomUtilization, SubjectDistribution,
    AnalyticsResponse, ChartData, WorkloadAnalysis, RoomAnalysis
)
from auth import require_auth

app = FastAPI(
    title="Analytics Service",
    description="Microservice for timetable analytics and insights",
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

# Configure matplotlib for non-interactive backend
plt.switch_backend('Agg')
sns.set_style("whitegrid")

class TimetableClient:
    def __init__(self, timetable_service_url: str = "http://localhost:8001"):
        self.timetable_service_url = timetable_service_url
    
    def get_timetable(self, timetable_id: str, token: str) -> dict:
        """Get timetable data from timetable service"""
        try:
            response = requests.get(
                f"{self.timetable_service_url}/timetables/{timetable_id}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to fetch timetable: {response.text}"
                )
        except requests.RequestException as e:
            raise HTTPException(
                status_code=503,
                detail=f"Timetable service unavailable: {str(e)}"
            )

@app.get("/")
async def root():
    return {"message": "Analytics Service is running", "port": 8002}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "analytics-service"}

@app.get("/workload/{timetable_id}", response_model=WorkloadAnalysis)
async def analyze_teacher_workload(
    timetable_id: str,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "student"))
):
    """Analyze teacher workload for a specific timetable"""
    try:
        # Fetch timetable data
        client = TimetableClient()
        timetable = client.get_timetable(timetable_id, authorization)
        
        # Calculate teacher workloads
        teacher_workloads = []
        teacher_hours = defaultdict(int)
        teacher_daily_hours = defaultdict(lambda: defaultdict(int))
        teacher_subjects = defaultdict(set)
        
        for cls in timetable["scheduled_classes"]:
            teacher_id = cls["teacher_id"]
            day = cls["day"]
            
            # Calculate hours (assuming 1 hour per class)
            teacher_hours[teacher_id] += 1
            teacher_daily_hours[teacher_id][day] += 1
            
            # Get subject name
            subject_name = next(
                (s["name"] for s in timetable["config"]["subjects"] if s["id"] == cls["subject_id"]),
                "Unknown"
            )
            teacher_subjects[teacher_id].add(subject_name)
        
        # Create teacher workload objects
        total_teaching_hours = sum(teacher_hours.values())
        max_possible_hours = len(timetable["config"]["teachers"]) * 40  # 40 hours per week
        
        for teacher in timetable["config"]["teachers"]:
            teacher_id = teacher["id"]
            hours = teacher_hours[teacher_id]
            workload_percentage = (hours / 40) * 100 if 40 > 0 else 0
            
            workload = TeacherWorkload(
                teacher_id=teacher_id,
                teacher_name=teacher["name"],
                total_hours=hours,
                daily_hours=dict(teacher_daily_hours[teacher_id]),
                subjects_taught=list(teacher_subjects[teacher_id]),
                workload_percentage=workload_percentage
            )
            teacher_workloads.append(workload)
        
        # Create chart data for bar chart
        labels = [w.teacher_name for w in teacher_workloads]
        data = [w.total_hours for w in teacher_workloads]
        
        # Generate bar chart
        plt.figure(figsize=(12, 6))
        bars = plt.bar(labels, data, color='skyblue', alpha=0.7)
        plt.title('Teacher Workload Analysis', fontsize=16, fontweight='bold')
        plt.xlabel('Teachers', fontsize=12)
        plt.ylabel('Total Teaching Hours', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for bar, value in zip(bars, data):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    str(value), ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        
        # Convert chart to base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
        img_buffer.seek(0)
        chart_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        plt.close()
        
        chart_data = ChartData(
            labels=labels,
            datasets=[{
                "label": "Teaching Hours",
                "data": data,
                "backgroundColor": "rgba(54, 162, 235, 0.6)",
                "borderColor": "rgba(54, 162, 235, 1)",
                "borderWidth": 1
            }]
        )
        
        average_workload = total_teaching_hours / len(timetable["config"]["teachers"]) if timetable["config"]["teachers"] else 0
        
        return WorkloadAnalysis(
            teacher_workloads=teacher_workloads,
            chart_data=chart_data,
            total_teaching_hours=total_teaching_hours,
            average_workload=average_workload
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing workload: {str(e)}")

@app.get("/room-utilization/{timetable_id}", response_model=RoomAnalysis)
async def analyze_room_utilization(
    timetable_id: str,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "student"))
):
    """Analyze room utilization for a specific timetable"""
    try:
        # Fetch timetable data
        client = TimetableClient()
        timetable = client.get_timetable(timetable_id, authorization)
        
        # Calculate room utilizations
        room_utilizations = []
        room_hours = defaultdict(int)
        room_daily_hours = defaultdict(lambda: defaultdict(int))
        room_subjects = defaultdict(set)
        
        for cls in timetable["scheduled_classes"]:
            room_id = cls["room_id"]
            day = cls["day"]
            
            # Calculate hours (assuming 1 hour per class)
            room_hours[room_id] += 1
            room_daily_hours[room_id][day] += 1
            
            # Get subject name
            subject_name = next(
                (s["name"] for s in timetable["config"]["subjects"] if s["id"] == cls["subject_id"]),
                "Unknown"
            )
            room_subjects[room_id].add(subject_name)
        
        # Create room utilization objects
        total_room_hours = sum(room_hours.values())
        total_possible_hours = len(timetable["config"]["rooms"]) * 45  # 45 hours per week (9 slots × 5 days)
        
        for room in timetable["config"]["rooms"]:
            room_id = room["id"]
            hours = room_hours[room_id]
            utilization_percentage = (hours / 45) * 100 if 45 > 0 else 0
            
            utilization = RoomUtilization(
                room_id=room_id,
                room_name=room["name"],
                total_hours=hours,
                utilization_percentage=utilization_percentage,
                subjects_scheduled=list(room_subjects[room_id]),
                daily_usage=dict(room_daily_hours[room_id])
            )
            room_utilizations.append(utilization)
        
        # Create pie chart data
        labels = [r.room_name for r in room_utilizations]
        data = [r.total_hours for r in room_utilizations]
        colors = plt.cm.Set3(range(len(labels)))
        
        # Generate pie chart
        plt.figure(figsize=(10, 8))
        wedges, texts, autotexts = plt.pie(data, labels=labels, autopct='%1.1f%%', 
                                          colors=colors, startangle=90)
        plt.title('Room Utilization Distribution', fontsize=16, fontweight='bold')
        plt.axis('equal')
        
        # Enhance text appearance
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        
        # Convert chart to base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
        img_buffer.seek(0)
        chart_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        plt.close()
        
        chart_data = ChartData(
            labels=labels,
            datasets=[{
                "label": "Room Usage Hours",
                "data": data,
                "backgroundColor": [f'rgba({int(c[0]*255)}, {int(c[1]*255)}, {int(c[2]*255)}, 0.6)' for c in colors],
                "borderColor": [f'rgba({int(c[0]*255)}, {int(c[1]*255)}, {int(c[2]*255)}, 1)' for c in colors],
                "borderWidth": 1
            }]
        )
        
        average_utilization = (total_room_hours / total_possible_hours) * 100 if total_possible_hours > 0 else 0
        
        return RoomAnalysis(
            room_utilizations=room_utilizations,
            chart_data=chart_data,
            total_room_hours=total_room_hours,
            average_utilization=average_utilization
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing room utilization: {str(e)}")

@app.get("/subject-distribution/{timetable_id}")
async def analyze_subject_distribution(
    timetable_id: str,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "student"))
):
    """Analyze subject distribution across timetable"""
    try:
        # Fetch timetable data
        client = TimetableClient()
        timetable = client.get_timetable(timetable_id, authorization)
        
        # Calculate subject statistics
        subject_stats = defaultdict(lambda: {
            "total_hours": 0,
            "teachers": set(),
            "rooms": set(),
            "students": set()
        })
        
        for cls in timetable["scheduled_classes"]:
            subject_id = cls["subject_id"]
            subject_stats[subject_id]["total_hours"] += 1
            subject_stats[subject_id]["teachers"].add(cls["teacher_id"])
            subject_stats[subject_id]["rooms"].add(cls["room_id"])
            subject_stats[subject_id]["students"].update(cls["student_group_ids"])
        
        # Create subject distribution objects
        subject_distributions = []
        for subject in timetable["config"]["subjects"]:
            subject_id = subject["id"]
            stats = subject_stats[subject_id]
            
            distribution = SubjectDistribution(
                subject_id=subject_id,
                subject_name=subject["name"],
                total_hours=stats["total_hours"],
                teacher_count=len(stats["teachers"]),
                room_count=len(stats["rooms"]),
                student_count=len(stats["students"])
            )
            subject_distributions.append(distribution)
        
        return {
            "subject_distributions": subject_distributions,
            "total_subjects": len(subject_distributions),
            "total_subject_hours": sum(d.total_hours for d in subject_distributions)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing subject distribution: {str(e)}")

@app.get("/dashboard/{timetable_id}")
async def get_analytics_dashboard(
    timetable_id: str,
    authorization: str = Header(None),
    current_user: dict = Depends(lambda: require_auth(authorization, "student"))
):
    """Get comprehensive analytics dashboard"""
    try:
        # Get all analytics data
        workload_data = await analyze_teacher_workload(timetable_id, authorization, current_user)
        room_data = await analyze_room_utilization(timetable_id, authorization, current_user)
        subject_data = await analyze_subject_distribution(timetable_id, authorization, current_user)
        
        # Calculate summary statistics
        summary = {
            "total_teaching_hours": workload_data.total_teaching_hours,
            "average_teacher_workload": workload_data.average_workload,
            "total_room_hours": room_data.total_room_hours,
            "average_room_utilization": room_data.average_utilization,
            "total_subject_hours": subject_data["total_subject_hours"],
            "total_subjects": subject_data["total_subjects"],
            "most_loaded_teacher": max(workload_data.teacher_workloads, key=lambda x: x.total_hours).teacher_name if workload_data.teacher_workloads else None,
            "most_utilized_room": max(room_data.room_utilizations, key=lambda x: x.total_hours).room_name if room_data.room_utilizations else None
        }
        
        return {
            "summary": summary,
            "workload_analysis": workload_data.dict(),
            "room_analysis": room_data.dict(),
            "subject_distribution": subject_data
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating dashboard: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
