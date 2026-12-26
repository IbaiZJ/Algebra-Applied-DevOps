from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.access import deny_by_default
from app.routes import auth, staff_accounts

app = FastAPI(title="Hospital Management API", dependencies=[Depends(deny_by_default)])
app.include_router(auth.router)
app.include_router(staff_accounts.router)


@app.exception_handler(RequestValidationError)
def explain_invalid_fields(_: Request, error: RequestValidationError) -> JSONResponse:
    """Say which fields are wrong without repeating the values, which can contain a password."""
    detail = [{"loc": item["loc"], "msg": item["msg"], "type": item["type"]} for item in error.errors()]
    return JSONResponse({"detail": detail}, status_code=422)


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the service is running. Exposes no internal details (NFR-19)."""
    return {"status": "ok"}
