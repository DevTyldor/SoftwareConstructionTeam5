from fastapi import APIRouter, Depends, HTTPException

from app.auth import check_access
from app.database import get_connection
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/item_groups", dependencies=[Depends(check_access)])


@router.get("")
def get_item_groups(connection=Depends(get_connection)):
    sql = "SELECT * FROM item_groups ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)


@router.get("/{item_group_id}")
def get_item_group(item_group_id: int, connection=Depends(get_connection)):
    if item_group_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM item_groups WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (item_group_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    return row_to_json(row)


@router.get("/{item_group_id}/items")
def get_items_in_item_group(item_group_id: int, connection=Depends(get_connection)):
    if item_group_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM item_groups WHERE id = %s LIMIT 1"
    item_group = connection.execute(sql, (item_group_id,)).fetchone()
    if item_group is None:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM items WHERE item_group_id = %s ORDER BY row_no"
    rows = connection.execute(sql, (item_group_id,)).fetchall()

    item_ids = []
    for row in rows:
        item_ids.append(row["id"])

    return item_ids
