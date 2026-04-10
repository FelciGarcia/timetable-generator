
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timetable-service'))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Timetable Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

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
