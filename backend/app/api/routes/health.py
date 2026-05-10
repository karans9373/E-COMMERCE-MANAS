from datetime import datetime, timezone

from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def healthcheck():
    return {"status": "ok", "service": "library-platform", "timestamp": datetime.now(timezone.utc).isoformat()}
