from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.access import RequirePermission
from app.dependencies import Db
from app.models import StaffAccount
from app.permissions import Permission
from app.routes.auth import AccountResponse

router = APIRouter(
    prefix="/staff-accounts",
    tags=["Staff accounts"],
    dependencies=[Depends(RequirePermission(Permission.MANAGE_STAFF_ACCOUNTS))],
)


class StaffAccountResponse(AccountResponse):
    active: bool


@router.get("")
def list_staff_accounts(db: Db) -> list[StaffAccountResponse]:
    """List the accounts. Creating and changing them belongs to US-15 and US-16."""
    accounts = db.scalars(select(StaffAccount).order_by(StaffAccount.username))
    return [StaffAccountResponse.model_validate(account) for account in accounts]
