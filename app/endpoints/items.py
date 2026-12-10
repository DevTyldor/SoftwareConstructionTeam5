from fastapi import APIRouter, Depends, HTTPException

from app.auth import check_access
from app.database import get_connection
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/items", dependencies=[Depends(check_access)])


@router.get("")
def get_items(connection=Depends(get_connection)):
    sql = "SELECT * FROM items ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)


@router.get("/{item_id}")
def get_item(item_id: int, connection=Depends(get_connection)):
    if item_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM items WHERE id = %s"
    row = connection.execute(sql, (item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    return row_to_json(row)


@router.get("/{item_id}/inventory")
def get_inventory_of_item(item_id: int, connection=Depends(get_connection)):
    if item_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM items WHERE id = %s"
    item = connection.execute(sql, (item_id,)).fetchone()
    if item is None:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM inventories WHERE item_id = %s ORDER BY row_no"
    rows = connection.execute(sql, (item_id,)).fetchall()
    return rows_to_json(rows)


@router.get("/{item_id}/inventory/totals")
def get_inventory_totals_of_item(item_id: int, connection=Depends(get_connection)):
    if item_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM items WHERE id = %s"
    item = connection.execute(sql, (item_id,)).fetchone()
    if item is None:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM inventories WHERE item_id = %s"
    rows = connection.execute(sql, (item_id,)).fetchall()

    total_expected = 0
    total_ordered = 0
    total_allocated = 0
    total_available = 0
    for row in rows:
        total_expected += row["quantity_expected"]
        total_ordered += row["quantity_ordered"]
        total_allocated += row["quantity_allocated"]
        total_available += row["quantity_on_hand"] - row["quantity_allocated"]

    totals = {
        "total_expected": total_expected,
        "total_ordered": total_ordered,
        "total_allocated": total_allocated,
        "total_available": total_available,
    }
    return totals
