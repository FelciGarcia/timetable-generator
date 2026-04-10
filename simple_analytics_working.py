import uvicorn
from fastapi import FastAPI

app = FastAPI(title="Analytics Service")

@app.get("/")
async def root():
    return {"message": "Analytics Service running", "port": 8002}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "analytics-service"}

@app.get("/workload/{timetable_id}")
async def workload(timetable_id: str):
    return {"message": "Workload analysis for timetable " + timetable_id}

@app.get("/room-utilization/{timetable_id}")
async def room_utilization(timetable_id: str):
    return {"message": "Room utilization for timetable " + timetable_id}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
