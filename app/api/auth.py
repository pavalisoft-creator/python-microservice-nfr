"""Authentication endpoints — demo token issuance."""

from fastapi import APIRouter, HTTPException, status

from app.api.schemas import TokenRequest, TokenResponse
from app.core.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Demo credentials — in production, users come from a database.
_DEMO_USERS: dict[str, dict] = {
    "admin": {
        "hashed_password": hash_password("changeme"),
        "scopes": ["items:read", "items:write", "admin"],
    },
    "reader": {
        "hashed_password": hash_password("changeme"),
        "scopes": ["items:read"],
    },
}


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Obtain JWT access token",
    description="Authenticate with username/password and receive a JWT bearer token.",
)
async def login(body: TokenRequest) -> TokenResponse:
    user = _DEMO_USERS.get(body.username)
    if user is None or not verify_password(body.password, user["hashed_password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(subject=body.username, scopes=user["scopes"])
    return TokenResponse(access_token=token)
