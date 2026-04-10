import uvicorn
from fastapi import FastAPI

app = FastAPI(title="Timetable Service")

@app.get("/")
async def root():
    return {"message": "Timetable Service running", "port": 8001}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "timetable-service"}

@app.get("/timetables")
async def get_timetables():
    return [{"id": "1", "name": "Sample Timetable", "total_classes": 25}]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
