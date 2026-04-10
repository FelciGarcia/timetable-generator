import uvicorn
from fastapi import FastAPI

app = FastAPI(title="Auth Service")

@app.get("/")
async def root():
    return {"message": "Auth Service running", "port": 8003}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "auth-service"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8003)
