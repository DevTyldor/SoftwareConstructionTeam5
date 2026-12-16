from fastapi import APIRouter, Depends, HTTPException, Response

from app.auth import check_access
from app.database import get_connection
from app.models.shipments import ShipmentIn
from app.models.shipment_items import ShipmentItemIn
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/shipment_items", dependencies=[Depends(check_access)])


@router.get("")
def get_shipment_items(connection=Depends(get_connection)):
    sql = "SELECT * FROM shipment_items ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)


@router.get("/{shipment_item_id}")
def get_shipment_item(shipment_item_id: int, connection=Depends(get_connection)):
    sql = "SELECT * FROM shipment_items WHERE id = %s"
    row = connection.execute(sql, (shipment_item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    return row_to_json(row)


@router.post("", status_code=201)
def add_shipment_item(shipment_item: ShipmentItemRowIn, connection=Depends(get_connection)):
    sql = "SELECT id FROM shipments WHERE id = %s"
    shipment = connection.execute(sql, (shipment_item.shipment_id,)).fetchone()
    if shipment is None:
        raise HTTPException(status_code=400)

    sql = "SELECT id FROM items WHERE id = %s"
    item = connection.execute(sql, (shipment_item.item_id,)).fetchone()
    if item is None:
        raise HTTPException(status_code=400)

    sql = """
        INSERT INTO shipment_items (shipment_id, item_id, amount)
        VALUES (%s, %s, %s)
        RETURNING id
    """
    values = (
        shipment_item.shipment_id,
        shipment_item.item_id,
        shipment_item.amount,
    )
    row = connection.execute(sql, values).fetchone()

    return {"id": row["id"]}


@router.put("/{shipment_item_id}")
def update_shipment_item(shipment_item_id: int, shipment_item: ShipmentItemRowIn, connection=Depends(get_connection)):
    sql = "SELECT id FROM shipment_items WHERE id = %s"
    row = connection.execute(sql, (shipment_item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM shipments WHERE id = %s"
    shipment = connection.execute(sql, (shipment_item.shipment_id,)).fetchone()
    if shipment is None:
        raise HTTPException(status_code=400)

    sql = "SELECT id FROM items WHERE id = %s"
    item = connection.execute(sql, (shipment_item.item_id,)).fetchone()
    if item is None:
        raise HTTPException(status_code=400)

    sql = """
        UPDATE shipment_items
        SET shipment_id = %s, item_id = %s, amount = %s
        WHERE id = %s
    """
    values = (
        shipment_item.shipment_id,
        shipment_item.item_id,
        shipment_item.amount,
        shipment_item_id,
    )
    connection.execute(sql, values)

    return Response(status_code=200)


@router.delete("/{shipment_item_id}")
def delete_shipment_item(shipment_item_id: int, connection=Depends(get_connection)):
    sql = "SELECT id FROM shipment_items WHERE id = %s"
    row = connection.execute(sql, (shipment_item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = "DELETE FROM shipment_items WHERE id = %s"
    connection.execute(sql, (shipment_item_id,))

    return Response(status_code=200)