
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'analytics-service'))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Analytics Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"message": "Analytics Service running", "port": 8002}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "analytics-service"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
