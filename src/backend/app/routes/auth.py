from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from app.authentication import InvalidCredentialsError
from app.dependencies import Auth
from app.models import Role

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: SecretStr = Field(min_length=1, max_length=128)


class AccountResponse(BaseModel):
    """What a signed-in person can see about their own account. Never includes the password hash."""

    model_config = ConfigDict(from_attributes=True)

    username: str
    full_name: str
    role: Role


class LoginResponse(BaseModel):
    token: str
    expires_at: datetime
    account: AccountResponse


@router.post("/login")
def log_in(credentials: LoginRequest, auth: Auth) -> LoginResponse:
    try:
        issued = auth.log_in(credentials.username, credentials.password.get_secret_value())
    except InvalidCredentialsError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "The username or the password is not correct.") from None
    account = AccountResponse.model_validate(issued.account)
    return LoginResponse(token=issued.token, expires_at=issued.expires_at, account=account)
