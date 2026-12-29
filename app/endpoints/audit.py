from fastapi import APIRouter, Depends

from app.auth import check_access
from app.database import get_connection

router = APIRouter(prefix="/api/v2/audit", dependencies=[Depends(check_access)])


@router.get("/inventory")
def get_inventory_audit(connection=Depends(get_connection)):
    sql = "SELECT * FROM inventory_audit ORDER BY id"
    return connection.execute(sql).fetchall()
