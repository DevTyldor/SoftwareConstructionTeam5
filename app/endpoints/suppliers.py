from fastapi import APIRouter, Depends, HTTPException

from app.auth import check_access
from app.database import get_connection
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/suppliers", dependencies=[Depends(check_access)])


@router.get("")
def get_suppliers(connection=Depends(get_connection)):
    sql = "SELECT * FROM suppliers ORDER BY row_no"
    rows = connection.execute(sql).fetchall()
    return rows_to_json(rows)


@router.get("/{supplier_id}")
def get_supplier(supplier_id: int, connection=Depends(get_connection)):
    if supplier_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM suppliers WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (supplier_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    return row_to_json(row)


@router.get("/{supplier_id}/items")
def get_items_of_supplier(supplier_id: int, connection=Depends(get_connection)):
    if supplier_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT id FROM suppliers WHERE id = %s LIMIT 1"
    supplier = connection.execute(sql, (supplier_id,)).fetchone()
    if supplier is None:
        raise HTTPException(status_code=404)

    sql = "SELECT * FROM items WHERE supplier_id = %s ORDER BY row_no"
    rows = connection.execute(sql, (supplier_id,)).fetchall()
    return rows_to_json(rows)
