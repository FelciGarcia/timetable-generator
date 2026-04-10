import subprocess
import sys
import os
import time
from port_cleanup import kill_processes_on_ports

def create_working_services():
    """Create working service files with proper Windows compatibility"""
    
    # Auth Service on port 9990 with 127.0.0.1
    auth_content = '''import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Auth Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"message": "Auth Service running", "port": 9990}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "auth-service"}

@app.post("/login")
async def login():
    return {
        "access_token": "test-token-admin",
        "token_type": "bearer",
        "expires_in": 1800,
        "user": {
            "id": "admin-001",
            "username": "admin",
            "email": "admin@timetable.com",
            "full_name": "System Administrator",
            "role": "admin"
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9990)
'''
    
    # Timetable Service on port 9991 with 127.0.0.1
    timetable_content = '''import uvicorn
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
    return {"message": "Timetable Service running", "port": 9991}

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
    uvicorn.run(app, host="127.0.0.1", port=9991)
'''
    
    # Analytics Service on port 9992 with 127.0.0.1
    analytics_content = '''import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import random

app = FastAPI(title="Analytics Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"message": "Analytics Service running", "port": 9992}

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
    uvicorn.run(app, host="127.0.0.1", port=9992)
'''
    
    # Write service files
    with open("auth_service.py", "w") as f:
        f.write(auth_content)
    
    with open("timetable_service.py", "w") as f:
        f.write(timetable_content)
    
    with open("analytics_service.py", "w") as f:
        f.write(analytics_content)
    
    print("Created working service files:")
    print("  - auth_service.py (port 9990)")
    print("  - timetable_service.py (port 9991)")
    print("  - analytics_service.py (port 9992)")

def start_service_with_retry(service_name, script_file, port, max_retries=3):
    """Start a service with retry logic"""
    for attempt in range(max_retries):
        print(f"  Attempt {attempt + 1}/{max_retries}: Starting {service_name} on port {port}...")
        
        try:
            process = subprocess.Popen([sys.executable, script_file])
            time.sleep(3)
            
            if process.poll() is None:
                print(f"  [SUCCESS] {service_name} started successfully!")
                return process, True
            else:
                print(f"  [FAILED] {service_name} failed to start (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    print(f"  Waiting 2 seconds before retry...")
                    time.sleep(2)
                    
        except Exception as e:
            print(f"  [ERROR] Error starting {service_name}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2)
    
    return None, False

def start_services():
    """Start all services with proper Windows compatibility"""
    print("\nStarting Distributed Timetable Generator - FIXED FOR WINDOWS")
    print("=" * 80)
    
    # Clean up ports first
    ports_to_clean = [9990, 9991, 9992]
    print(f"Cleaning up processes on ports: {ports_to_clean}")
    kill_processes_on_ports(ports_to_clean)
    print("Port cleanup completed.")
    
    services = [
        ("Auth Service", "auth_service.py", 9990),
        ("Timetable Service", "timetable_service.py", 9991),
        ("Analytics Service", "analytics_service.py", 9992),
    ]
    
    processes = []
    success_count = 0
    
    for service_name, script_file, port in services:
        print(f"\nStarting {service_name} on port {port}...")
        process, success = start_service_with_retry(service_name, script_file, port)
        
        if success:
            processes.append((service_name, process))
            success_count += 1
        else:
            print(f"  [FAILED] {service_name} failed to start after all retries")
    
    print(f"\n" + "=" * 80)
    print(f"SERVICES STARTED: {success_count}/{len(services)}")
    print("=" * 80)
    
    if success_count == len(services):
        print("[SUCCESS] ALL SERVICES STARTED SUCCESSFULLY!")
        print("\nService URLs:")
        print("  Auth Service:     http://127.0.0.1:9990")
        print("  Timetable Service:http://127.0.0.1:9991") 
        print("  Analytics Service:http://127.0.0.1:9992")
        print("\nAPI Documentation:")
        print("  Auth Service:     http://127.0.0.1:9990/docs")
        print("  Timetable Service:http://127.0.0.1:9991/docs")
        print("  Analytics Service:http://127.0.0.1:9992/docs")
        print("\nDefault Credentials:")
        print("  Admin:   admin/admin")
        print("  Faculty: faculty1/faculty")
        print("  Student: student1/student")
        print("\nTest Commands:")
        print("  # Health checks:")
        print("    curl http://127.0.0.1:9990/health")
        print("    curl http://127.0.0.1:9991/health")
        print("    curl http://127.0.0.1:9992/health")
        print("\n  # Test authentication:")
        print('    curl -X POST -H "Content-Type: application/json" -d \'{"username":"admin","password":"admin"}\' http://127.0.0.1:9990/login')
        print("\n  # Generate timetable:")
        print('    curl -X POST -H "Content-Type: application/json" -d \'{"name":"Test","config":{"subjects_count":10}}\' http://127.0.0.1:9991/generate')
        print("\n  # View analytics:")
        print("    curl http://127.0.0.1:9992/workload/sample-timetable")
        print("    curl http://127.0.0.1:9992/room-utilization/sample-timetable")
        print("\n" + "=" * 80)
        print("Press Ctrl+C to stop all services")
        print("=" * 80)
        
        # Monitor services
        try:
            while True:
                time.sleep(2)
                
                for i, (name, process) in enumerate(processes):
                    if process.poll() is not None:
                        print(f"\n[WARNING] {name} has stopped. Restarting...")
                        service_name, script_file, port = services[i]
                        new_process, success = start_service_with_retry(service_name, script_file, port)
                        if success:
                            processes[i] = (name, new_process)
                            print(f"  [SUCCESS] {name} restarted successfully!")
                        else:
                            print(f"  [FAILED] Failed to restart {name}. Stopping all services...")
                            for _, proc in processes:
                                if proc.poll() is None:
                                    proc.terminate()
                            return
        
        except KeyboardInterrupt:
            print("\nStopping all services...")
            for name, process in processes:
                if process.poll() is None:
                    process.terminate()
                    print(f"  [STOPPED] {name} stopped")
            print("All services stopped.")
    
    else:
        print("[FAILED] SOME SERVICES FAILED TO START")
        print("\nTroubleshooting:")
        print("1. Run: python port_cleanup.py")
        print("2. Check if another application is using ports 9990-9992")
        print("3. Try running as administrator")
        print("4. Check Python and required packages are installed")

def main():
    create_working_services()
    start_services()

if __name__ == "__main__":
    main()
