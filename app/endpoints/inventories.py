from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from psycopg.errors import UniqueViolation

from app.audit import add_audit_row
from app.auth import check_access
from app.database import get_connection
from app.models.inventories import InventoryIn
from app.rows import rows_to_json

router = APIRouter(prefix="/api/v1/inventories", dependencies=[Depends(check_access)])


def get_timestamp():
    # https://stackoverflow.com/a/63731605
    # https://stackoverflow.com/a/10944136
    # https://www.geeksforgeeks.org/python/how-to-remove-timezone-information-from-datetime-object-in-python/
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z"


@router.get("")
def get_inventories(connection=Depends(get_connection)):
    sql = "SELECT * FROM inventories ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)


def update_inventory(connection, user, inventory, existing):
    sql = """
        UPDATE inventories
        SET quantity_on_hand = %s,
            quantity_expected = COALESCE(%s, quantity_expected),
            quantity_ordered = COALESCE(%s, quantity_ordered),
            quantity_allocated = COALESCE(%s, quantity_allocated),
            created_at = %s, updated_at = %s
        WHERE item_id = %s AND location_id = %s
        RETURNING *
    """
    now = get_timestamp()
    values = (
        inventory.quantity_on_hand,
        inventory.quantity_expected,
        inventory.quantity_ordered,
        inventory.quantity_allocated,
        now,
        now,
        inventory.item_id,
        inventory.location_id,
    )
    updated = connection.execute(sql, values).fetchone()

    action = "inventory updated"
    add_audit_row(connection, user, action, updated, "quantity_on_hand", existing["quantity_on_hand"])
    add_audit_row(connection, user, action, updated, "quantity_expected", existing["quantity_expected"])
    add_audit_row(connection, user, action, updated, "quantity_ordered", existing["quantity_ordered"])
    add_audit_row(connection, user, action, updated, "quantity_allocated", existing["quantity_allocated"])


@router.post("")
def add_inventory(inventory: InventoryIn, user=Depends(check_access), connection=Depends(get_connection)):
    sql = "SELECT id FROM items WHERE id = %s"
    item = connection.execute(sql, (inventory.item_id,)).fetchone()
    if item is None:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM locations WHERE id = %s LIMIT 1"
    location = connection.execute(sql, (inventory.location_id,)).fetchone()
    if location is None:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM inventories WHERE item_id = %s AND location_id = %s FOR UPDATE"
    existing = connection.execute(sql, (inventory.item_id, inventory.location_id)).fetchone()
    if existing is not None:
        update_inventory(connection, user, inventory, existing)
        return Response(status_code=201)

    quantity_expected = inventory.quantity_expected
    if quantity_expected is None:
        quantity_expected = 0

    quantity_ordered = inventory.quantity_ordered
    if quantity_ordered is None:
        quantity_ordered = 0

    quantity_allocated = inventory.quantity_allocated
    if quantity_allocated is None:
        quantity_allocated = 0

    now = get_timestamp()

    sql = """
        INSERT INTO inventories (
            item_id, location_id, quantity_on_hand, quantity_expected,
            quantity_ordered, quantity_allocated, created_at, updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING *
    """
    values = (
        inventory.item_id,
        inventory.location_id,
        inventory.quantity_on_hand,
        quantity_expected,
        quantity_ordered,
        quantity_allocated,
        now,
        now,
    )
    try:
        created = connection.execute(sql, values).fetchone()
    except UniqueViolation:
        raise HTTPException(status_code=409)

    action = "inventory created"
    add_audit_row(connection, user, action, created, "quantity_on_hand", None)
    add_audit_row(connection, user, action, created, "quantity_expected", None)
    add_audit_row(connection, user, action, created, "quantity_ordered", None)
    add_audit_row(connection, user, action, created, "quantity_allocated", None)

    return Response(status_code=201)
