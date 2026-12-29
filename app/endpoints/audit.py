from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth import check_access
from app.database import get_connection

router = APIRouter(prefix="/api/v2/audit", dependencies=[Depends(check_access)])


def make_audit_sql(item, from_date, to_date):
    sql = "SELECT * FROM inventory_audit WHERE 1 = 1"
    values = []

    if item is not None:
        sql = sql + " AND item_id = %s"
        values.append(item)

    if from_date is not None:
        sql = sql + " AND LEFT(changed_at, 10) >= %s"
        values.append(str(from_date))

    if to_date is not None:
        sql = sql + " AND LEFT(changed_at, 10) <= %s"
        values.append(str(to_date))

    sql = sql + " ORDER BY id"
    return sql, values


@router.get("/inventory")
def get_inventory_audit(
    item: int | None = Query(default=None, gt=0),
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    connection=Depends(get_connection),
):
    if from_date is not None and to_date is not None and from_date > to_date:
        raise HTTPException(status_code=400, detail="From cannot be after to.")

    sql, values = make_audit_sql(item, from_date, to_date)
    return connection.execute(sql, values).fetchall()
