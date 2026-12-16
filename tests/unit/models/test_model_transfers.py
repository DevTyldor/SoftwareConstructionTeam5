import pytest
from pydantic import ValidationError

from app.models.transfers import TransferIn


def make_transfer(**changes):
    transfer = {
        "id": 1,
        "reference": "TRF-000001",
        "from_location_id": 1,
        "to_location_id": 2,
    }
    transfer.update(changes)
    return transfer


# Happy flow

def test_valid_transfer():
    transfer = TransferIn(**make_transfer())

    assert transfer.id == 1
    assert transfer.transfer_status is None
    assert transfer.created_at is None
    assert transfer.updated_at is None
    assert transfer.items is None


def test_valid_transfer_with_dates():
    transfer = TransferIn(**make_transfer(
        created_at="2025-03-03T05:50:10Z",
        updated_at="2025-03-04T10:00:00+00:00",
    ))

    assert transfer.created_at == "2025-03-03T05:50:10Z"
    assert transfer.updated_at == "2025-03-04T10:00:00+00:00"


@pytest.mark.parametrize("reference", ["TRF-000001", "TRF-123456", "TRF-999999"])
def test_valid_reference(reference):
    assert TransferIn(**make_transfer(reference=reference)).reference == reference


@pytest.mark.parametrize("status", ["Scheduled", "Processed", None])
def test_valid_transfer_status(status):
    assert TransferIn(**make_transfer(transfer_status=status)).transfer_status == status


def test_valid_transfer_with_items():
    transfer = TransferIn(**make_transfer(items=[
        {"item_id": 1, "amount": 5},
        {"item_id": 2, "amount": 10},
    ]))

    assert len(transfer.items) == 2
    assert transfer.items[0].item_id == 1
    assert transfer.items[0].amount == 5
    assert transfer.items[1].item_id == 2
    assert transfer.items[1].amount == 10


@pytest.mark.parametrize("items", [None, []])
def test_valid_transfer_without_items(items):
    assert TransferIn(**make_transfer(items=items)).items == items


# Validation flow

@pytest.mark.parametrize("reference", [
    "TRF-12345",
    "TRF-1234567",
    "TRF123456",
    "trf-123456",
    "TRF-12345A",
    "SHP-123456",
])
def test_invalid_reference(reference):
    with pytest.raises(ValidationError):
        TransferIn(**make_transfer(reference=reference))


@pytest.mark.parametrize("status", ["scheduled", "PROCESSED", "Pending", "Completed", "Scheduled "])
def test_invalid_transfer_status(status):
    with pytest.raises(ValidationError):
        TransferIn(**make_transfer(transfer_status=status))


@pytest.mark.parametrize("field", ["reference", "transfer_status", "created_at", "updated_at"])
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        TransferIn(**make_transfer(**{field: value}))


@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize("value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025"])
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        TransferIn(**make_transfer(**{field: value}))


@pytest.mark.parametrize("field", ["id", "from_location_id", "to_location_id"])
@pytest.mark.parametrize("id_value", [0, -1])
def test_id_must_be_positive(field, id_value):
    with pytest.raises(ValidationError):
        TransferIn(**make_transfer(**{field: id_value}))


@pytest.mark.parametrize("items", [
    {"item_id": 1, "amount": 5},
    [None],
    [{"item_id": 1}],
    [{"amount": 5}],
    [{"item_id": 0, "amount": 5}],
    [{"item_id": -1, "amount": 5}],
    [{"item_id": 1, "amount": 0}],
    [{"item_id": 1, "amount": -1}],
])
def test_invalid_items(items):
    with pytest.raises(ValidationError):
        TransferIn(**make_transfer(items=items))


# Strict and extra fields

@pytest.mark.parametrize("field", ["id", "from_location_id", "to_location_id"])
def test_id_as_string_not_allowed(field):
    with pytest.raises(ValidationError):
        TransferIn(**make_transfer(**{field: "5"}))


@pytest.mark.parametrize("item", [
    {"item_id": "1", "amount": 5},
    {"item_id": 1, "amount": "5"},
    {"item_id": 1, "amount": 5, "qwerty": "x"},
])
def test_invalid_item_fields(item):
    with pytest.raises(ValidationError):
        TransferIn(**make_transfer(items=[item]))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        TransferIn(**make_transfer(qwerty="x"))


@pytest.mark.parametrize("field", ["id", "reference", "from_location_id", "to_location_id"])
def test_missing_required_field(field):
    data = make_transfer()
    del data[field]

    with pytest.raises(ValidationError):
        TransferIn(**data)