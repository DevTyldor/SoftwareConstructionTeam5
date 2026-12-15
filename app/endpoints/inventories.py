from fastapi import APIRouter, Depends

from app.auth import check_access
from app.database import get_connection
from app.rows import rows_to_json

router = APIRouter(prefix="/api/v1/inventories", dependencies=[Depends(check_access)])


@router.get("")
def get_inventories(connection=Depends(get_connection)):
    sql = "SELECT * FROM inventories ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)
