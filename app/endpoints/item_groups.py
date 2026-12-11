from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response

from app.auth import check_access
from app.database import get_connection
from app.models.item_groups import ItemGroupIn
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/item_groups", dependencies=[Depends(check_access)])


def get_timestamp():
    # https://stackoverflow.com/a/63731605
    # https://stackoverflow.com/a/10944136
    # https://www.geeksforgeeks.org/python/how-to-remove-timezone-information-from-datetime-object-in-python/
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z"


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


@router.post("")
def add_item_group(item_group: ItemGroupIn, connection=Depends(get_connection)):
    sql = "SELECT id FROM item_groups WHERE id = %s LIMIT 1"
    existing = connection.execute(sql, (item_group.id,)).fetchone()
    if existing is not None:
        raise HTTPException(status_code=409)

    now = get_timestamp()

    sql = """
        INSERT INTO item_groups (id, name, description, created_at, updated_at)
        VALUES (%s, %s, %s, %s, %s)
    """
    values = (item_group.id, item_group.name, item_group.description, now, now)
    connection.execute(sql, values)

    return Response(status_code=201)


@router.put("/{item_group_id}")
def update_item_group(item_group_id: int, item_group: ItemGroupIn, connection=Depends(get_connection)):
    if item_group_id <= 0:
        raise HTTPException(status_code=404)

    if item_group.id != item_group_id:
        raise HTTPException(status_code=400)

    sql = "SELECT row_no FROM item_groups WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (item_group_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = """
        UPDATE item_groups
        SET name = %s, description = %s, created_at = %s, updated_at = %s
        WHERE row_no = %s
    """
    now = get_timestamp()
    values = (item_group.name, item_group.description, item_group.created_at, now, row["row_no"])
    connection.execute(sql, values)

    return Response(status_code=200)


@router.delete("/{item_group_id}")
def delete_item_group(item_group_id: int, connection=Depends(get_connection)):
    if item_group_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT row_no FROM item_groups WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (item_group_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM items WHERE item_group_id = %s LIMIT 1"
    item = connection.execute(sql, (item_group_id,)).fetchone()
    if item is not None:
        raise HTTPException(status_code=409)

    sql = "DELETE FROM item_groups WHERE row_no = %s"
    connection.execute(sql, (row["row_no"],))

    return Response(status_code=200)
