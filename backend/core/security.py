import os
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

load_dotenv()

# Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "development_secret_key_12345")
ALGORITHM = "HS256"

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Validates the JWT token from the Authorization header.
    Returns the user payload (dict) if valid.
    """
    token = credentials.credentials
    try:
        # Decode token
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
        
        # Verify essential claims - accept id, sub, or email
        user_id = payload.get("id") or payload.get("sub") or payload.get("email")
        
        if not user_id:
             raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload - missing user identifier",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
        # Normalize payload to always have 'id' field
        payload["id"] = user_id
        if "email" in payload and "id" not in payload:
            # If only email exists, use it as the ID (for Node.js compatibility)
            payload["id"] = payload["email"]
        
        
        return payload

    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
