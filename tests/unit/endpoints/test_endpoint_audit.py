from datetime import date

from app.endpoints.audit import make_audit_sql

def test_audit_sql_without_filters():
    sql, values = make_audit_sql(None, None, None)

    assert "AND" not in sql
    assert sql.endswith("ORDER BY id")
    assert values == []


def test_audit_sql_with_all_filters():
    sql, values = make_audit_sql(2, date(2026, 12, 1), date(2026, 12, 31))

    assert sql.count("AND") == 3
    assert values == [2, "2026-12-01", "2026-12-31"]


def test_audit_sql_only_item():
    sql, values = make_audit_sql(2, None, None)

    assert "item_id = %s" in sql
    assert "changed_at" not in sql
    assert values == [2]


def test_audit_sql_only_from():
    sql, values = make_audit_sql(None, date(2026, 12, 1), None)

    assert "LEFT(changed_at, 10) >= %s" in sql
    assert values == ["2026-12-01"]


def test_audit_sql_only_to():
    sql, values = make_audit_sql(None, None, date(2026, 12, 31))

    assert "LEFT(changed_at, 10) <= %s" in sql
    assert values == ["2026-12-31"]
