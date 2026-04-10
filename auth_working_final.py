import uvicorn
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
    uvicorn.run(app, host="127.0.0.30", port=9990)
