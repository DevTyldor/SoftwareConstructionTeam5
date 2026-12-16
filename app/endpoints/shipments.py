from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from psycopg.errors import UniqueViolation

from app.auth import check_access
from app.database import get_connection
from app.models.shipments import ShipmentIn
from app.models.shipment_items import ShipmentItemIn
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/shipments", dependencies=[Depends(check_access)])


def get_timestamp():
    return datetime.now(timezone.utc).isoformat()


@router.get("")
def get_shipments(connection=Depends(get_connection)):
    sql = "SELECT * FROM shipments ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)


@router.get("/{shipment_id}")
def get_shipment(shipment_id: int, connection=Depends(get_connection)):
    sql = "SELECT * FROM shipments WHERE id = %s"
    row = connection.execute(sql, (shipment_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    return row_to_json(row)


@router.get("/{shipment_id}/orders")
def get_orders_of_shipment(shipment_id: int, connection=Depends(get_connection)):
    sql = "SELECT order_id FROM shipments WHERE id = %s"
    shipment = connection.execute(sql, (shipment_id,)).fetchone()
    if shipment is None:
        raise HTTPException(status_code=404)

    if shipment["order_id"] is None:
        return []
    return [shipment["order_id"]]


@router.get("/{shipment_id}/items")
def get_items_of_shipment(shipment_id: int, connection=Depends(get_connection)):
    sql = "SELECT id FROM shipments WHERE id = %s"
    shipment = connection.execute(sql, (shipment_id,)).fetchone()
    if shipment is None:
        raise HTTPException(status_code=404)

    sql = "SELECT item_id, amount FROM shipment_items WHERE shipment_id = %s ORDER BY row_no"
    rows = connection.execute(sql, (shipment_id,)).fetchall()
    return rows_to_json(rows)


@router.post("")
def add_shipment(shipment: ShipmentIn, connection=Depends(get_connection)):
    sql = "SELECT id FROM orders WHERE id = %s"
    order = connection.execute(sql, (shipment.order_id,)).fetchone()
    if order is None:
        raise HTTPException(status_code=400)

    now = get_timestamp()

    sql = """
        INSERT INTO shipments (
            id, reference, order_id, shipment_date, shipment_type,
            shipment_status, carrier_name, shipping_method, payment_type,
            created_at, updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (
        shipment.id,
        shipment.reference,
        shipment.order_id,
        shipment.shipment_date,
        shipment.shipment_type,
        shipment.shipment_status,
        shipment.carrier_name,
        shipment.shipping_method,
        shipment.payment_type,
        now,
        now,
    )
    try:
        with connection.transaction():
            connection.execute(sql, values)

            if shipment.items is not None:
                sql = "INSERT INTO shipment_items (shipment_id, item_id, amount) VALUES (%s, %s, %s)"
                for item in shipment.items:
                    connection.execute(sql, (shipment.id, item.item_id, item.amount))
    except UniqueViolation:
        raise HTTPException(status_code=409)

    return Response(status_code=201)


@router.put("/{shipment_id}")
def update_shipment(shipment_id: int, shipment: ShipmentIn, connection=Depends(get_connection)):
    if shipment.id != shipment_id:
        raise HTTPException(status_code=400)

    sql = "SELECT id FROM shipments WHERE id = %s"
    row = connection.execute(sql, (shipment_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM orders WHERE id = %s"
    order = connection.execute(sql, (shipment.order_id,)).fetchone()
    if order is None:
        raise HTTPException(status_code=400)

    now = get_timestamp()

    sql = """
        UPDATE shipments
        SET reference = %s, order_id = %s, shipment_date = %s,
            shipment_type = %s, shipment_status = %s, carrier_name = %s,
            shipping_method = %s, payment_type = %s, updated_at = %s
        WHERE id = %s
    """
    values = (
        shipment.reference,
        shipment.order_id,
        shipment.shipment_date,
        shipment.shipment_type,
        shipment.shipment_status,
        shipment.carrier_name,
        shipment.shipping_method,
        shipment.payment_type,
        now,
        shipment_id,
    )
    connection.execute(sql, values)

    return Response(status_code=200)


@router.put("/{shipment_id}/orders")
def update_orders_of_shipment(shipment_id: int, order_ids: list[int], connection=Depends(get_connection)):
    sql = "SELECT order_id FROM shipments WHERE id = %s"
    row = connection.execute(sql, (shipment_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    if len(order_ids) > 1:
        raise HTTPException(status_code=400)

    new_order_id = order_ids[0] if order_ids else None
    old_order_id = row["order_id"]

    if new_order_id is not None:
        sql = "SELECT id FROM orders WHERE id = %s"
        order = connection.execute(sql, (new_order_id,)).fetchone()
        if order is None:
            raise HTTPException(status_code=400)

    now = get_timestamp()

    with connection.transaction():
        if old_order_id is not None and old_order_id != new_order_id:
            sql = "UPDATE orders SET order_status = 'Scheduled', updated_at = %s WHERE id = %s"
            connection.execute(sql, (now, old_order_id))

        if new_order_id is not None:
            sql = "UPDATE orders SET order_status = 'Packed', updated_at = %s WHERE id = %s"
            connection.execute(sql, (now, new_order_id))

        sql = "UPDATE shipments SET order_id = %s, updated_at = %s WHERE id = %s"
        connection.execute(sql, (new_order_id, now, shipment_id))

    return Response(status_code=200)


@router.put("/{shipment_id}/items")
def update_items_of_shipment(shipment_id: int, items: list[ShipmentItemIn], connection=Depends(get_connection)):
    sql = "SELECT id FROM shipments WHERE id = %s"
    row = connection.execute(sql, (shipment_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    now = get_timestamp()

    with connection.transaction():
        sql = "DELETE FROM shipment_items WHERE shipment_id = %s"
        connection.execute(sql, (shipment_id,))

        sql = "INSERT INTO shipment_items (shipment_id, item_id, amount) VALUES (%s, %s, %s)"
        for item in items:
            connection.execute(sql, (shipment_id, item.item_id, item.amount))

        sql = "UPDATE shipments SET updated_at = %s WHERE id = %s"
        connection.execute(sql, (now, shipment_id))

    return Response(status_code=200)


@router.delete("/{shipment_id}")
def delete_shipment(shipment_id: int, connection=Depends(get_connection)):
    sql = "SELECT id FROM shipments WHERE id = %s"
    row = connection.execute(sql, (shipment_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    with connection.transaction():
        sql = "DELETE FROM shipment_items WHERE shipment_id = %s"
        connection.execute(sql, (shipment_id,))

        sql = "DELETE FROM shipments WHERE id = %s"
        connection.execute(sql, (shipment_id,))

    return Response(status_code=200)