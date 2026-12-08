import pytest
from pydantic import ValidationError


from app.models.orders import OrderIn, OrderItemIn


def make_order(**changes):
    order = {
        "id": 1,
        "client_id": 1,
        "order_date": "2025-03-03T05:50:10Z",
        "request_date": "2025-03-10T05:50:10Z",
        "reference": "ORD-0001",
        "customer_po_number": "PO-12345",
        "order_status": "Pending",
        "shipping_notes": "Leave at the front desk",
        "warehouse_id": 1,
        "ship_to_client_id": 2,
        "bill_to_client_id": 3,
    }
    order.update(changes)
    return order


# Happy flow


def test_valid_order():
    order = OrderIn(**make_order())

    assert order.id == 1
    assert order.order_status == "Pending"
    assert order.created_at is None
    assert order.updated_at is None


def test_valid_order_with_dates():
    order = OrderIn(
        **make_order(
            created_at="2025-03-03T05:50:10Z",
            updated_at="2025-03-04T10:00:00+00:00",
        )
    )

    assert order.created_at == "2025-03-03T05:50:10Z"


def test_shipping_notes_can_be_none():
    order = OrderIn(**make_order(shipping_notes=None))

    assert order.shipping_notes is None


@pytest.mark.parametrize("status", ["Pending", "Shipped", "Delivered"])
def test_valid_status(status):
    assert OrderIn(**make_order(order_status=status)).order_status == status


@pytest.mark.parametrize("reference", ["ORD-0001", "abc123", "A-b-1"])
def test_valid_reference(reference):
    assert OrderIn(**make_order(reference=reference)).reference == reference


# Validation flow


@pytest.mark.parametrize("reference", ["ORD 1", "ORD_1", "ORD!", "ORD/1"])
def test_invalid_reference(reference):
    with pytest.raises(ValidationError):
        OrderIn(**make_order(reference=reference))


@pytest.mark.parametrize("po_number", ["PO 123", "PO_123", "PO#123"])
def test_invalid_po_number(po_number):
    with pytest.raises(ValidationError):
        OrderIn(**make_order(customer_po_number=po_number))


@pytest.mark.parametrize("status", ["pending", "Cancelled", "Pending "])
def test_invalid_status(status):
    with pytest.raises(ValidationError):
        OrderIn(**make_order(order_status=status))


@pytest.mark.parametrize(
    "field",
    [
        "order_date",
        "request_date",
        "reference",
        "customer_po_number",
        "order_status",
        "shipping_notes",
    ],
)
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        OrderIn(**make_order(**{field: value}))


@pytest.mark.parametrize(
    "field", ["order_date", "request_date", "created_at", "updated_at"]
)
@pytest.mark.parametrize("value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025"])
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        OrderIn(**make_order(**{field: value}))


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "client_id",
        "warehouse_id",
        "ship_to_client_id",
        "bill_to_client_id",
    ],
)
@pytest.mark.parametrize("value", [0, -1])
def test_id_must_be_positive(field, value):
    with pytest.raises(ValidationError):
        OrderIn(**make_order(**{field: value}))


@pytest.mark.parametrize("field", ["reference", "customer_po_number", "shipping_notes"])
def test_text_too_long(field):
    with pytest.raises(ValidationError):
        OrderIn(**make_order(**{field: "a" * 256}))


# Strict and extra fields


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "client_id",
        "warehouse_id",
        "ship_to_client_id",
        "bill_to_client_id",
    ],
)
def test_id_as_string_not_allowed(field):
    with pytest.raises(ValidationError):
        OrderIn(**make_order(**{field: "5"}))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        OrderIn(**make_order(qwerty="x"))


@pytest.mark.parametrize(
    "field",
    [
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
    ],
)
def test_missing_required_field(field):
    data = make_order()
    del data[field]

    with pytest.raises(ValidationError):
        OrderIn(**data)


# Order items


def test_valid_order_item():
    item = OrderItemIn(item_id=1, amount=5, unit_price=9.99)

    assert item.item_id == 1
    assert item.amount == 5
    assert item.unit_price == 9.99


def test_order_item_unit_price_is_optional():
    item = OrderItemIn(item_id=1, amount=5)

    assert item.unit_price is None


@pytest.mark.parametrize("field", ["item_id", "amount"])
def test_order_item_as_string_not_allowed(field):
    data = {"item_id": 1, "amount": 5}
    data[field] = "5"

    with pytest.raises(ValidationError):
        OrderItemIn(**data)


@pytest.mark.parametrize("field", ["item_id", "amount"])
def test_order_item_missing_required_field(field):
    data = {"item_id": 1, "amount": 5}
    del data[field]

    with pytest.raises(ValidationError):
        OrderItemIn(**data)
