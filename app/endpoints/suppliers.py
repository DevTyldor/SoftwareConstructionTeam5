from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response

from app.auth import check_access
from app.database import get_connection
from app.models.suppliers import SupplierIn
from app.rows import row_to_json, rows_to_json

router = APIRouter(prefix="/api/v1/suppliers", dependencies=[Depends(check_access)])


def get_timestamp():
    # https://stackoverflow.com/a/63731605
    # https://stackoverflow.com/a/10944136
    # https://www.geeksforgeeks.org/python/how-to-remove-timezone-information-from-datetime-object-in-python/
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z"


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


@router.post("")
def add_supplier(supplier: SupplierIn, connection=Depends(get_connection)):
    sql = "SELECT id FROM suppliers WHERE id = %s LIMIT 1"
    existing = connection.execute(sql, (supplier.id,)).fetchone()
    if existing is not None:
        raise HTTPException(status_code=409)

    now = get_timestamp()

    sql = """
        INSERT INTO suppliers (
            id, code, name, address, city, zip_code, province, country,
            contact_name, phone_number, reference, created_at, updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (
        supplier.id,
        supplier.code,
        supplier.name,
        supplier.address,
        supplier.city,
        supplier.zip_code,
        supplier.province,
        supplier.country,
        supplier.contact_name,
        supplier.phone_number,
        supplier.reference,
        now,
        now,
    )
    connection.execute(sql, values)

    return Response(status_code=201)


@router.put("/{supplier_id}")
def update_supplier(supplier_id: int, supplier: SupplierIn, connection=Depends(get_connection)):
    if supplier_id <= 0:
        raise HTTPException(status_code=404)

    if supplier.id != supplier_id:
        raise HTTPException(status_code=400)

    sql = "SELECT row_no FROM suppliers WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (supplier_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    now = get_timestamp()

    sql = """
        UPDATE suppliers
        SET code = %s, name = %s, address = %s, city = %s, zip_code = %s,
            province = %s, country = %s, contact_name = %s, phone_number = %s,
            reference = %s, created_at = %s, updated_at = %s
        WHERE row_no = %s
    """
    values = (
        supplier.code,
        supplier.name,
        supplier.address,
        supplier.city,
        supplier.zip_code,
        supplier.province,
        supplier.country,
        supplier.contact_name,
        supplier.phone_number,
        supplier.reference,
        supplier.created_at,
        now,
        row["row_no"],
    )
    connection.execute(sql, values)

    return Response(status_code=200)


@router.delete("/{supplier_id}")
def delete_supplier(supplier_id: int, connection=Depends(get_connection)):
    if supplier_id <= 0:
        raise HTTPException(status_code=404)

    sql = "SELECT row_no FROM suppliers WHERE id = %s ORDER BY row_no LIMIT 1"
    row = connection.execute(sql, (supplier_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404)

    sql = "DELETE FROM suppliers WHERE row_no = %s"
    connection.execute(sql, (row["row_no"],))

    return Response(status_code=200)
