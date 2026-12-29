from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response

from app.audit import add_audit_row
from app.auth import check_access
from app.database import get_connection
from app.models.transfers import TransferIn
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/transfers", dependencies=[Depends(check_access)])


def get_timestamp():
    # https://stackoverflow.com/a/63731605
    # https://stackoverflow.com/a/10944136
    # https://www.geeksforgeeks.org/python/how-to-remove-timezone-information-from-datetime-object-in-python/
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z"


def get_items_of_transfer(connection, transfer_id):
    sql = "SELECT item_id, amount FROM transfer_items WHERE transfer_id = %s ORDER BY id"
    rows = connection.execute(sql, (transfer_id,)).fetchall()
    return rows_to_json(rows)


def add_items_to_transfer(connection, transfer_id, items):
    for item in items:
        sql = "INSERT INTO transfer_items (transfer_id, item_id, amount) VALUES (%s, %s, %s)"
        values = (transfer_id, item.item_id, item.amount)
        connection.execute(sql, values)


@router.get("")
def get_transfers(connection=Depends(get_connection)):
    sql = "SELECT * FROM transfers ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    transfers = rows_to_json(rows)

    sql = "SELECT transfer_id, item_id, amount FROM transfer_items ORDER BY id"
    item_rows = connection.execute(sql).fetchall()

    # per transfer een lijst met items, zo hoeft het niet 800x een query
    items_per_transfer = {}
    for row in item_rows:
        transfer_id = row["transfer_id"]
        if transfer_id not in items_per_transfer:
            items_per_transfer[transfer_id] = []

        item = {"item_id": row["item_id"], "amount": row["amount"]}
        items_per_transfer[transfer_id].append(item)

    for transfer in transfers:
        transfer["items"] = items_per_transfer.get(transfer["id"], [])

    return transfers


@router.get("/{transfer_id}")
def get_transfer(transfer_id: int, connection=Depends(get_connection)):
    if transfer_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM transfers WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (transfer_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    transfer = row_to_json(row)
    transfer["items"] = get_items_of_transfer(connection, transfer_id)

    return transfer


@router.get("/{transfer_id}/items")
def get_items_in_transfer(transfer_id: int, connection=Depends(get_connection)):
    if transfer_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM transfers WHERE id = %s LIMIT 1"
    transfer = connection.execute(sql, (transfer_id,)).fetchone()
    if transfer is None:
        raise HTTPException(status_code=404)

    return get_items_of_transfer(connection, transfer_id)


@router.post("")
def add_transfer(transfer: TransferIn, connection=Depends(get_connection)):
    sql = "SELECT id FROM transfers WHERE id = %s LIMIT 1"
    existing = connection.execute(sql, (transfer.id,)).fetchone()
    if existing is not None:
        raise HTTPException(status_code=409)

    now = get_timestamp()

    # een nieuwe transfer is altijd Scheduled
    sql = """
        INSERT INTO transfers (
            id, reference, from_location_id, to_location_id,
            transfer_status, created_at, updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    values = (
        transfer.id,
        transfer.reference,
        transfer.from_location_id,
        transfer.to_location_id,
        "Scheduled",
        now,
        now,
    )
    connection.execute(sql, values)

    if transfer.items is not None:
        add_items_to_transfer(connection, transfer.id, transfer.items)

    return Response(status_code=201)


@router.put("/{transfer_id}")
def update_transfer(transfer_id: int, transfer: TransferIn, connection=Depends(get_connection)):
    if transfer_id <= 0:
        raise HTTPException(status_code=404)

    if transfer.id != transfer_id:
        raise HTTPException(status_code=400)

    sql = "SELECT row_no FROM transfers WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (transfer_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = """
        UPDATE transfers
        SET reference = %s, from_location_id = %s, to_location_id = %s,
            transfer_status = %s, created_at = %s, updated_at = %s
        WHERE row_no = %s
    """
    now = get_timestamp()
    values = (
        transfer.reference,
        transfer.from_location_id,
        transfer.to_location_id,
        transfer.transfer_status,
        transfer.created_at,
        now,
        row["row_no"],
    )
    connection.execute(sql, values)

    if transfer.items is not None:
        sql = "DELETE FROM transfer_items WHERE transfer_id = %s"
        connection.execute(sql, (transfer_id,))
        add_items_to_transfer(connection, transfer_id, transfer.items)

    return Response(status_code=200)


def get_needed_amounts(connection, transfer_id):
    needed = {}
    for item in get_items_of_transfer(connection, transfer_id):
        item_id = item["item_id"]
        if item_id not in needed:
            needed[item_id] = 0
        needed[item_id] = needed[item_id] + item["amount"]

    return needed


def remove_stock(connection, user, item_id, location_id, amount, now):
    sql = """
        UPDATE inventories
        SET quantity_on_hand = quantity_on_hand - %s, updated_at = %s
        WHERE item_id = %s AND location_id = %s
        RETURNING *
    """
    updated = connection.execute(sql, (amount, now, item_id, location_id)).fetchone()

    old_value = updated["quantity_on_hand"] + amount
    add_audit_row(connection, user, "transfer committed", updated, "quantity_on_hand", old_value)


def add_stock(connection, user, item_id, location_id, amount, now):
    action = "transfer committed"

    sql = "SELECT item_id FROM inventories WHERE item_id = %s AND location_id = %s"
    inventory = connection.execute(sql, (item_id, location_id)).fetchone()

    if inventory is None:
        sql = """
            INSERT INTO inventories (
                item_id, location_id, quantity_on_hand, quantity_expected,
                quantity_ordered, quantity_allocated, created_at, updated_at
            )
            VALUES (%s, %s, %s, 0, 0, 0, %s, %s)
            RETURNING *
        """
        created = connection.execute(sql, (item_id, location_id, amount, now, now)).fetchone()

        add_audit_row(connection, user, action, created, "quantity_on_hand", None)
        add_audit_row(connection, user, action, created, "quantity_expected", None)
        add_audit_row(connection, user, action, created, "quantity_ordered", None)
        add_audit_row(connection, user, action, created, "quantity_allocated", None)
    else:
        sql = """
            UPDATE inventories
            SET quantity_on_hand = quantity_on_hand + %s, updated_at = %s
            WHERE item_id = %s AND location_id = %s
            RETURNING *
        """
        updated = connection.execute(sql, (amount, now, item_id, location_id)).fetchone()

        old_value = updated["quantity_on_hand"] - amount
        add_audit_row(connection, user, action, updated, "quantity_on_hand", old_value)


@router.put("/{transfer_id}/commit")
def commit_transfer(transfer_id: int, user=Depends(check_access), connection=Depends(get_connection)):
    if transfer_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM transfers WHERE id = %s ORDER BY row_no LIMIT 1"
    transfer = connection.execute(sql, (transfer_id,)).fetchone()
    if transfer is None:
        raise HTTPException(status_code=404)

    if transfer["transfer_status"] == "Processed":
        raise HTTPException(status_code=409)

    from_location_id = transfer["from_location_id"]
    to_location_id = transfer["to_location_id"]

    needed = get_needed_amounts(connection, transfer_id)

    sql = "SELECT quantity_on_hand FROM inventories WHERE item_id = %s AND location_id = %s"
    for item_id in needed:
        source = connection.execute(sql, (item_id, from_location_id)).fetchone()
        if source is None:
            raise HTTPException(status_code=400)
        if source["quantity_on_hand"] < needed[item_id]:
            raise HTTPException(status_code=400)

    now = get_timestamp()

    for item_id in needed:
        amount = needed[item_id]
        remove_stock(connection, user, item_id, from_location_id, amount, now)
        add_stock(connection, user, item_id, to_location_id, amount, now)

    sql = "UPDATE transfers SET transfer_status = %s, updated_at = %s WHERE row_no = %s"
    connection.execute(sql, ("Processed", now, transfer["row_no"]))

    return Response(status_code=200)


@router.delete("/{transfer_id}")
def delete_transfer(transfer_id: int, connection=Depends(get_connection)):
    if transfer_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT row_no FROM transfers WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (transfer_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = "DELETE FROM transfer_items WHERE transfer_id = %s"
    connection.execute(sql, (transfer_id,))

    sql = "DELETE FROM transfers WHERE row_no = %s"
    connection.execute(sql, (row["row_no"],))

    return Response(status_code=200)
