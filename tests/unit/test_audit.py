from app.audit import add_audit_row


# Neppe database ff voor testen
class FakeConnection:
    def __init__(self):
        self.saved = []

    def execute(self, sql, values):
        self.saved.append(values)


def make_inventory():
    return {
        "item_id": 2,
        "location_id": 3,
        "quantity_on_hand": 25,
        "updated_at": "2026-12-29T12:00:00Z",
    }


def test_audit_row_changed_value():
    connection = FakeConnection()

    add_audit_row(connection, {"app": "qwerty"}, "inventory updated", make_inventory(), "quantity_on_hand", 10)

    assert connection.saved == [
        ("2026-12-29T12:00:00Z", "qwerty", "inventory updated", 2, 3, "quantity_on_hand", 10, 25)
    ]


def test_audit_row_new_inventory():
    connection = FakeConnection()

    add_audit_row(connection, {"app": "qwerty"}, "inventory created", make_inventory(), "quantity_on_hand", None)

    assert len(connection.saved) == 1
    assert connection.saved[0][6] is None
    assert connection.saved[0][7] == 25


def test_audit_row_same_value():
    connection = FakeConnection()

    add_audit_row(connection, {"app": "qwerty"}, "inventory updated", make_inventory(), "quantity_on_hand", 25)

    assert connection.saved == []
