from fastapi import APIRouter, Depends, HTTPException

from app.auth import check_access
from app.database import get_connection
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/transfers", dependencies=[Depends(check_access)])


def get_items_of_transfer(connection, transfer_id):
    sql = "SELECT item_id, amount FROM transfer_items WHERE transfer_id = %s ORDER BY id"
    rows = connection.execute(sql, (transfer_id,)).fetchall()
    return rows_to_json(rows)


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
