from fastapi import APIRouter, Depends

from shared.auth import require_role
from shared.config import settings

router = APIRouter(prefix="/config", tags=["config"])


@router.get("")
async def get_config(admin: dict = Depends(require_role("admin"))):
    return {
        "overdue_fine_per_day": settings.overdue_fine_per_day,
        "suspension_overdue_threshold": settings.suspension_overdue_threshold,
        "jwt_access_expire_minutes": settings.jwt_access_expire_minutes,
        "jwt_refresh_expire_days": settings.jwt_refresh_expire_days,
    }
