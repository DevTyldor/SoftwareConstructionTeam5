from datetime import date

from app.endpoints.reports import make_orders_sql, orders_to_csv


def make_order(**changes):
    order = {
        "id": 99901,
        "client_id": 1,
        "order_date": "2025-03-03T05:50:10Z",
        "request_date": "2025-03-10T05:50:10Z",
        "reference": "qwerty",
        "customer_po_number": "qwerty",
        "order_status": "Pending",
        "shipping_notes": None,
        "warehouse_id": 1,
        "ship_to_client_id": 2,
        "bill_to_client_id": 3,
        "created_at": "2025-03-03T05:50:10Z",
        "updated_at": "2025-03-03T05:50:10Z",
    }
    order.update(changes)
    return order


# Csv text


def test_csv_header():
    text = orders_to_csv([])
    lines = text.splitlines()

    assert len(lines) == 1
    assert lines[0].startswith("id;client_id;order_date;")
    assert lines[0].endswith(";created_at;updated_at")


def test_csv_one_order():
    text = orders_to_csv([make_order()])
    lines = text.splitlines()

    assert len(lines) == 2
    assert lines[1] == (
        "99901;1;2025-03-03T05:50:10Z;2025-03-10T05:50:10Z;qwerty;qwerty;"
        "Pending;;1;2;3;2025-03-03T05:50:10Z;2025-03-03T05:50:10Z"
    )


def test_csv_semicolon_in_text():
    text = orders_to_csv([make_order(shipping_notes='qwerty; "qwerty"')])

    assert '"qwerty; ""qwerty"""' in text


# Sql with filters


def test_sql_without_filters():
    sql, values = make_orders_sql(None, None, None)

    assert "AND" not in sql
    assert sql.endswith("ORDER BY row_no")
    assert values == []


def test_sql_with_all_filters():
    sql, values = make_orders_sql(date(2025, 1, 1), date(2025, 1, 31), "Pending")

    assert sql.count("AND") == 3
    assert values == ["2025-01-01", "2025-01-31", "Pending"]


def test_sql_only_status():
    sql, values = make_orders_sql(None, None, "Shipped")

    assert "order_status = %s" in sql
    assert "order_date" not in sql
    assert values == ["Shipped"]
