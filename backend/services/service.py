import jwt
from config import SECRET_KEY
from flask import request

def verify_jwt(token):
    try:
        if not token:
            token = request.headers.get("Authorization", None)
        if not token:
            return None
        # Remove "Bearer " if present
        if token.startswith("Bearer "):
            token = token.split(" ")[1]
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return decoded
    except Exception as e:
        print("JWT verification failed:", e)
        return None
