import csv
import io
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.auth import check_access
from app.database import get_connection
from app.rows import rows_to_json

router = APIRouter(prefix="/api/v2/reports", dependencies=[Depends(check_access)])

ORDER_COLUMNS = [
    "id",
    "client_id",
    "order_date",
    "request_date",
    "reference",
    "customer_po_number",
    "order_status",
    "shipping_notes",
    "warehouse_id",
    "ship_to_client_id",
    "bill_to_client_id",
    "created_at",
    "updated_at",
]

ORDER_STATUSES = ["Pending", "Shipped", "Delivered"]

# https://stackoverflow.com/a/44462572
def orders_to_csv(orders):
    text = io.StringIO()

    # heb voor een puntkomma gekozen jongens ipv een comma, want ik denk dat sommige orders kommas kunnen bevatten. CSV is meestal ook puntkomma
    writer = csv.DictWriter(text, fieldnames=ORDER_COLUMNS, delimiter=";")
    writer.writeheader()
    for order in orders:
        writer.writerow(order)

    return text.getvalue()


def make_orders_sql(from_date, to_date, status):
    sql = "SELECT * FROM orders WHERE 1 = 1"
    values = []

    # order_date is tekst zoals 2025-03-05T04:42:29Z, de eerste 10 tekens zijn de datum
    if from_date is not None:
        sql = sql + " AND LEFT(order_date, 10) >= %s"
        values.append(str(from_date))

    if to_date is not None:
        sql = sql + " AND LEFT(order_date, 10) <= %s"
        values.append(str(to_date))

    if status is not None:
        sql = sql + " AND order_status = %s"
        values.append(status)

    sql = sql + " ORDER BY row_no"
    return sql, values


@router.get("/orders")
def get_orders_report(
    format: str,
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    status: str | None = None,
    connection=Depends(get_connection),
):
    if format != "csv":
        raise HTTPException(status_code=400, detail="Only format=csv is supported.")

    if from_date is not None and to_date is not None and from_date > to_date:
        raise HTTPException(status_code=400, detail="From cannot be after to.")

    if status is not None and status not in ORDER_STATUSES:
        raise HTTPException(status_code=400, detail="Status must be Pending, Shipped or Delivered.")

    sql, values = make_orders_sql(from_date, to_date, status)
    rows = connection.execute(sql, values).fetchall()
    orders = rows_to_json(rows)

    content = orders_to_csv(orders)
    headers = {"Content-Disposition": 'attachment; filename="orders.csv"'}
    return Response(content=content, media_type="text/csv", headers=headers)
