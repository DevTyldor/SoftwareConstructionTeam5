from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from psycopg.errors import UniqueViolation

from app.auth import check_access
from app.database import get_connection
from app.models.items import ItemIn
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/items", dependencies=[Depends(check_access)])


def get_timestamp():
    # https://stackoverflow.com/a/63731605
    # https://stackoverflow.com/a/10944136
    # https://www.geeksforgeeks.org/python/how-to-remove-timezone-information-from-datetime-object-in-python/
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z"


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


@router.post("")
def add_item(item: ItemIn, connection=Depends(get_connection)):
    sql = "SELECT id FROM items WHERE id = %s"
    existing = connection.execute(sql, (item.id,)).fetchone()
    if existing is not None:
        raise HTTPException(status_code=409)

    sql = "SELECT id FROM item_lines WHERE id = %s"
    item_line = connection.execute(sql, (item.item_line_id,)).fetchone()
    if item_line is None:
        raise HTTPException(status_code=400)

    now = get_timestamp()

    sql = """
        INSERT INTO items (
            id, code, description, barcode, model_number, commodity_code,
            unit_weight, item_line_id, item_group_id, item_type_id,
            min_purchase_qty, case_size, packaging_type, order_multiple,
            supplier_id, supplier_sku, created_at, updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (
        item.id,
        item.code,
        item.description,
        item.barcode,
        item.model_number,
        item.commodity_code,
        item.unit_weight,
        item.item_line_id,
        item.item_group_id,
        item.item_type_id,
        item.min_purchase_qty,
        item.case_size,
        item.packaging_type,
        item.order_multiple,
        item.supplier_id,
        item.supplier_sku,
        now,
        now,
    )
    try:
        connection.execute(sql, values)
    except UniqueViolation:
        raise HTTPException(status_code=409)

    return Response(status_code=201)


@router.put("/{item_id}")
def update_item(item_id: int, item: ItemIn, connection=Depends(get_connection)):
    if item_id <= 0:
        raise HTTPException(status_code=404)

    if item.id != item_id:
        raise HTTPException(status_code=400)

    sql = "SELECT id FROM items WHERE id = %s"
    row = connection.execute(sql, (item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    now = get_timestamp()

    sql = """
        UPDATE items
        SET code = %s, description = %s, barcode = %s, model_number = %s,
            commodity_code = %s, unit_weight = %s, unit_weight_text = NULL,
            item_line_id = %s, item_group_id = %s, item_type_id = %s,
            min_purchase_qty = %s, case_size = %s, packaging_type = %s,
            order_multiple = %s, supplier_id = %s, supplier_sku = %s,
            created_at = %s, updated_at = %s
        WHERE id = %s
    """
    values = (
        item.code,
        item.description,
        item.barcode,
        item.model_number,
        item.commodity_code,
        item.unit_weight,
        item.item_line_id,
        item.item_group_id,
        item.item_type_id,
        item.min_purchase_qty,
        item.case_size,
        item.packaging_type,
        item.order_multiple,
        item.supplier_id,
        item.supplier_sku,
        item.created_at,
        now,
        item_id,
    )
    connection.execute(sql, values)

    return Response(status_code=200)


@router.delete("/{item_id}")
def delete_item(item_id: int, connection=Depends(get_connection)):
    if item_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM items WHERE id = %s"
    row = connection.execute(sql, (item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = "DELETE FROM items WHERE id = %s"
    connection.execute(sql, (item_id,))

    return Response(status_code=200)
