import jwt
import os
import sys
from datetime import datetime, timedelta

# Configuration (Must match backend/.env)
JWT_SECRET = "development_secret_key_12345"
ALGORITHM = "HS256"

def generate_token(user_id="EMP-001"):
    payload = {
        "id": user_id,
        "sub": user_id,
        "email": "test.user@company.com",
        "role": "user",
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(days=1)
    }
    
    token = jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)
    return token

if __name__ == "__main__":
    user_id = sys.argv[1] if len(sys.argv) > 1 else "EMP-001"
    token = generate_token(user_id)
    print(f"\n🔑 Generated Token for User: {user_id}\n")
    print(token)
    print("\nCommand to test:")
    print(f'curl -X POST "http://localhost:8000/chat/" -H "Authorization: Bearer {token}" -H "Content-Type: application/json" -d \'{{"session_id": "test", "message": "hi"}}\'')
