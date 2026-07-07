import jwt
from app.config import jwt_settings
from datetime import datetime, timedelta, timezone
from app.models import UserModel
from app.exceptions import TokenValidationError
from app.repository import get_user_repository, UserRepository
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uuid


ALGORITHM = "ES256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15


def create_access_token(user: UserModel) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        "iss": "user-service",
        "aud": "resume-ai"
    }

    return jwt.encode(payload, jwt_settings.private_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            jwt_settings.public_key,
            algorithms=[ALGORITHM],
            audience="resume-ai",
            issuer="user-service"
        )
    except jwt.PyJWTError:
        raise TokenValidationError()


bearer_scheme = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    repository: UserRepository = Depends(get_user_repository)
) -> UserModel:
    payload = decode_access_token(credentials.credentials)
    user_id = uuid.UUID(payload["sub"])

    user = await repository.get_by_id(user_id)
    if user is None:
        raise TokenValidationError()
    
    return user