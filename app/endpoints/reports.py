import csv
import io

from fastapi import APIRouter, Depends, HTTPException, Response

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

# https://stackoverflow.com/a/44462572
def orders_to_csv(orders):
    text = io.StringIO()

    # jongens, puntkomma hier ipv komma want nederlandse excel splitst anders niet in kolommen
    writer = csv.DictWriter(text, fieldnames=ORDER_COLUMNS, delimiter=";")
    writer.writeheader()
    for order in orders:
        writer.writerow(order)

    return text.getvalue()


@router.get("/orders")
def get_orders_report(format: str, connection=Depends(get_connection)):
    if format != "csv":
        raise HTTPException(status_code=400, detail="Only format=csv is supported.")

    sql = "SELECT * FROM orders ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    orders = rows_to_json(rows)

    content = orders_to_csv(orders)
    headers = {"Content-Disposition": 'attachment; filename="orders.csv"'}
    return Response(content=content, media_type="text/csv", headers=headers)
