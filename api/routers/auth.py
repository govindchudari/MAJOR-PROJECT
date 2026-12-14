"""Authentication endpoints (Login, Refresh, TOTP MFA)."""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from common.auth import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, decode_token, generate_totp_secret, verify_totp_code
)

router = APIRouter()

# In-memory mock user store for API tests/demonstration
MOCK_USERS = {
    "admin": {
        "username": "admin",
        "hashed_password": hash_password("AdminPass123!"),
        "role": "admin",
        "totp_secret": "JBSWY3DPEHPK3PXP"
    },
    "examiner": {
        "username": "examiner",
        "hashed_password": hash_password("ExaminerPass123!"),
        "role": "examiner",
        "totp_secret": None
    }
}

class LoginRequest(BaseModel):
    username: str
    password: str
    totp_code: str | None = None

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshRequest(BaseModel):
    refresh_token: str

@router.post("/token", response_model=TokenResponse)
def login(request: LoginRequest):
    user = MOCK_USERS.get(request.username)
    if not user or not verify_password(request.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    if user["totp_secret"]:
        if not request.totp_code or not verify_totp_code(user["totp_secret"], request.totp_code):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing MFA TOTP code"
            )

    token_data = {"sub": user["username"], "role": user["role"]}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data)
    )

@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: RefreshRequest):
    try:
        payload = decode_token(request.refresh_token)
        if payload.get("token_type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
        
        token_data = {"sub": payload.get("sub"), "role": payload.get("role")}
        return TokenResponse(
            access_token=create_access_token(token_data),
            refresh_token=create_refresh_token(token_data)
        )
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
