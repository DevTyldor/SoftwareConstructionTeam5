from fastapi import APIRouter, Depends, HTTPException

from app.auth import check_access
from app.database import get_connection
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/item_types", dependencies=[Depends(check_access)])


@router.get("")
def get_item_types(connection=Depends(get_connection)):
    sql = "SELECT * FROM item_types ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)


@router.get("/{item_type_id}")
def get_item_type(item_type_id: int, connection=Depends(get_connection)):
    if item_type_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM item_types WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (item_type_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    return row_to_json(row)
