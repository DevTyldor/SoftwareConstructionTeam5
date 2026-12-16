import pytest
from pydantic import ValidationError

from app.models.shipments import ShipmentIn


def make_shipment(**changes):
    shipment = {
        "id": 1,
        "reference": "SHP-000001",
        "order_id": 1,
        "shipment_date": "2025-03-05T18:51:53Z",
        "shipment_type": "Incoming",
        "shipment_status": "Scheduled",
        "carrier_name": "DHL Parcel",
        "shipping_method": "Standard",
        "payment_type": "Automated",
    }
    shipment.update(changes)
    return shipment


# Happy flow

def test_valid_shipment():
    shipment = ShipmentIn(**make_shipment())

    assert shipment.id == 1
    assert shipment.created_at is None
    assert shipment.updated_at is None


def test_valid_shipment_with_dates():
    shipment = ShipmentIn(**make_shipment(
        created_at="2025-03-03T05:50:10Z",
        updated_at="2025-03-04T10:00:00+00:00",
    ))

    assert shipment.created_at == "2025-03-03T05:50:10Z"
    assert shipment.updated_at == "2025-03-04T10:00:00+00:00"


@pytest.mark.parametrize("reference", ["SHP-000001", "SHP-123456", "SHP-999999"])
def test_valid_reference(reference):
    assert ShipmentIn(**make_shipment(reference=reference)).reference == reference


@pytest.mark.parametrize("carrier_name", ["DHL", "DHL Parcel", "José Émile"])
def test_valid_carrier_name(carrier_name):
    assert ShipmentIn(**make_shipment(carrier_name=carrier_name)).carrier_name == carrier_name


@pytest.mark.parametrize("shipment_type", ["Incoming", "Outgoing"])
def test_valid_shipment_type(shipment_type):
    assert ShipmentIn(**make_shipment(shipment_type=shipment_type)).shipment_type == shipment_type


@pytest.mark.parametrize("shipment_status", ["Scheduled", "Transit", "Delivered"])
def test_valid_shipment_status(shipment_status):
    assert ShipmentIn(**make_shipment(shipment_status=shipment_status)).shipment_status == shipment_status


@pytest.mark.parametrize("shipping_method", ["Standard", "Express", "Freight", "Overnight"])
def test_valid_shipping_method(shipping_method):
    assert ShipmentIn(**make_shipment(shipping_method=shipping_method)).shipping_method == shipping_method


@pytest.mark.parametrize("payment_type", ["Automated", "Manual"])
def test_valid_payment_type(payment_type):
    assert ShipmentIn(**make_shipment(payment_type=payment_type)).payment_type == payment_type


# Validation flow

@pytest.mark.parametrize("reference", ["SHP-12345", "SHP-1234567", "SHP123456", "shp-123456", "SHP-12345A", "ORD-123456"])
def test_invalid_reference(reference):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(reference=reference))


@pytest.mark.parametrize("carrier_name", ["DHL2", "DHL!", "DHL@Home", "123", "DHL-Parcel"])
def test_invalid_carrier_name(carrier_name):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(carrier_name=carrier_name))


@pytest.mark.parametrize("shipment_type", ["incoming", "OUTGOING", "Internal"])
def test_invalid_shipment_type(shipment_type):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(shipment_type=shipment_type))


@pytest.mark.parametrize("shipment_status", ["scheduled", "In Transit", "Cancelled"])
def test_invalid_shipment_status(shipment_status):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(shipment_status=shipment_status))


@pytest.mark.parametrize("shipping_method", ["standard", "Priority", "Same Day"])
def test_invalid_shipping_method(shipping_method):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(shipping_method=shipping_method))


@pytest.mark.parametrize("payment_type", ["automated", "manual", "Cash"])
def test_invalid_payment_type(payment_type):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(payment_type=payment_type))


@pytest.mark.parametrize("field", [
    "reference", "shipment_date", "shipment_type", "shipment_status",
    "carrier_name", "shipping_method", "payment_type",
])
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(**{field: value}))


@pytest.mark.parametrize("field", ["shipment_date", "created_at", "updated_at"])
@pytest.mark.parametrize("value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025"])
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        ShipmentIn(**make_shipment(**{field: value}))


@pytest.mark.parametrize("id_value", [0, -1])
def test_id_must_be_positive(id_value):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(id=id_value))


@pytest.mark.parametrize("order_id", [0, -1])
def test_order_id_must_be_positive(order_id):
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(order_id=order_id))


def test_carrier_name_too_long():
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(carrier_name="a" * 256))


# Strict and extra fields

def test_id_as_string_not_allowed():
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(id="5"))


def test_order_id_as_string_not_allowed():
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(order_id="5"))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        ShipmentIn(**make_shipment(qwerty="x"))


@pytest.mark.parametrize("field", [
    "id", "reference", "order_id", "shipment_date", "shipment_type",
    "shipment_status", "carrier_name", "shipping_method", "payment_type",
])
def test_missing_required_field(field):
    data = make_shipment()
    del data[field]

    with pytest.raises(ValidationError):
        ShipmentIn(**data)