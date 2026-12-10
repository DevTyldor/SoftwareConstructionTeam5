from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from psycopg.errors import UniqueViolation

from app.auth import check_access
from app.database import get_connection
from app.models.item_lines import ItemLineIn
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/item_lines", dependencies=[Depends(check_access)])


def get_timestamp():
    # https://stackoverflow.com/a/63731605
    # https://stackoverflow.com/a/10944136
    # https://www.geeksforgeeks.org/python/how-to-remove-timezone-information-from-datetime-object-in-python/
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z"


@router.get("")
def get_item_lines(connection=Depends(get_connection)):
    sql = "SELECT * FROM item_lines ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)


@router.get("/{item_line_id}")
def get_item_line(item_line_id: int, connection=Depends(get_connection)):
    if item_line_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM item_lines WHERE id = %s"
    row = connection.execute(sql, (item_line_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    return row_to_json(row)


@router.get("/{item_line_id}/items")
def get_items_in_item_line(item_line_id: int, connection=Depends(get_connection)):
    if item_line_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM item_lines WHERE id = %s"
    item_line = connection.execute(sql, (item_line_id,)).fetchone()
    if item_line is None:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM items WHERE item_line_id = %s ORDER BY row_no"
    rows = connection.execute(sql, (item_line_id,)).fetchall()

    item_ids = []
    for row in rows:
        item_ids.append(row["id"])

    return item_ids


@router.post("")
def add_item_line(item_line: ItemLineIn, connection=Depends(get_connection)):
    sql = "SELECT id FROM item_lines WHERE id = %s"
    existing = connection.execute(sql, (item_line.id,)).fetchone()
    if existing is not None:
        raise HTTPException(status_code=409)

    now = get_timestamp()

    sql = """
        INSERT INTO item_lines (id, name, description, created_at, updated_at)
        VALUES (%s, %s, %s, %s, %s)
    """
    values = (item_line.id, item_line.name, item_line.description, now, now)
    try:
        connection.execute(sql, values)
    except UniqueViolation:
        raise HTTPException(status_code=409)

    return Response(status_code=201)


@router.put("/{item_line_id}")
def update_item_line(item_line_id: int, item_line: ItemLineIn, connection=Depends(get_connection)):
    if item_line_id <= 0:
        raise HTTPException(status_code=404)

    if item_line.id != item_line_id:
        raise HTTPException(status_code=400)

    sql = "SELECT id FROM item_lines WHERE id = %s"
    row = connection.execute(sql, (item_line_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = """
        UPDATE item_lines
        SET name = %s, description = %s, created_at = %s, updated_at = %s
        WHERE id = %s
    """
    now = get_timestamp()
    values = (item_line.name, item_line.description, item_line.created_at, now, item_line_id)
    connection.execute(sql, values)

    return Response(status_code=200)


@router.delete("/{item_line_id}")
def delete_item_line(item_line_id: int, connection=Depends(get_connection)):
    if item_line_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM item_lines WHERE id = %s"
    row = connection.execute(sql, (item_line_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM items WHERE item_line_id = %s LIMIT 1"
    item = connection.execute(sql, (item_line_id,)).fetchone()
    if item is not None:
        raise HTTPException(status_code=409)

    sql = "DELETE FROM item_lines WHERE id = %s"
    connection.execute(sql, (item_line_id,))

    return Response(status_code=200)
