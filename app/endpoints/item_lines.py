from fastapi import APIRouter, Depends

from app.auth import check_access

router = APIRouter(prefix="/api/v1/item_lines", dependencies=[Depends(check_access)])
