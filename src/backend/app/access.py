"""Access control of the API. A route needs a session unless it is listed in PUBLIC_ROUTES (NFR-01)."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.dependencies import Auth
from app.models import StaffAccount
from app.permissions import Permission, is_allowed

PUBLIC_ROUTES = frozenset({("GET", "/health"), ("POST", "/auth/login")})

_bearer = HTTPBearer(auto_error=False)
Bearer = Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)]


def current_token(credentials: Bearer) -> str:
    if credentials is None:
        raise _not_signed_in()
    return credentials.credentials


def current_account(token: Annotated[str, Depends(current_token)], auth: Auth) -> StaffAccount:
    account = auth.account_for(token)
    if account is None:
        raise _not_signed_in()
    return account


CurrentToken = Annotated[str, Depends(current_token)]
CurrentAccount = Annotated[StaffAccount, Depends(current_account)]


class RequirePermission:
    """Dependency for the routes that only some roles can use."""

    def __init__(self, permission: Permission) -> None:
        self._permission = permission

    def __call__(self, account: CurrentAccount) -> None:
        if not is_allowed(account.role, self._permission):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Your role does not allow this operation.")


def deny_by_default(request: Request, credentials: Bearer, auth: Auth) -> None:
    """Applied to the whole application, so a new route is protected even if its author forgets it."""
    if (request.method, request.scope["route"].path) not in PUBLIC_ROUTES:
        current_account(current_token(credentials), auth)


def _not_signed_in() -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in to continue.", headers={"WWW-Authenticate": "Bearer"})
