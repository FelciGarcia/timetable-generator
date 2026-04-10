import requests
from models import UserRole
from fastapi import HTTPException, status
from typing import Optional

class AuthClient:
    def __init__(self, auth_service_url: str = "http://localhost:8003"):
        self.auth_service_url = auth_service_url
    
    async def verify_token(self, token: str) -> Optional[dict]:
        """Verify JWT token with auth service"""
        try:
            response = requests.post(
                f"{self.auth_service_url}/verify",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
        except requests.RequestException:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Auth service unavailable"
            )
    
    async def check_permission(self, token: str, required_role: str) -> bool:
        """Check if user has required role"""
        user_data = await self.verify_token(token)
        if not user_data:
            return False
        
        user_role = user_data.get("role")
        if user_role == "admin":
            return True
        elif user_role == "faculty" and required_role in ["faculty", "student"]:
            return True
        elif user_role == "student" and required_role == "student":
            return True
        
        return False

# Dependency for protected routes
async def require_auth(token: str, required_role: str = "student"):
    """Authentication dependency"""
    auth_client = AuthClient()
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_data = await auth_client.verify_token(token)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not await auth_client.check_permission(token, required_role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    return user_data
