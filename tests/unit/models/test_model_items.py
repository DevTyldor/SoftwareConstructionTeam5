import pytest
from pydantic import ValidationError

from app.models.items import ItemIn


def make_item(**changes):
    item = {
        "id": 99901,
        "code": "ITM-000001",
        "description": "qwerty",
        "barcode": "4313291212776",
        "model_number": "VS-10414",
        "commodity_code": 1,
        "unit_weight": 1.5,
        "item_line_id": 1,
        "item_group_id": 1,
        "item_type_id": 1,
        "min_purchase_qty": 1,
        "case_size": 1,
        "packaging_type": "Case",
        "order_multiple": 1,
        "supplier_id": 1,
        "supplier_sku": "SKU-9642297",
        "created_at": "2025-03-03T05:50:10Z",
        "updated_at": "2025-03-03T05:50:10Z",
    }
    item.update(changes)
    return item


# Happy flow


def test_item_valid():
    item = ItemIn.model_validate(make_item())

    assert item.id == 99901
    assert item.code == "ITM-000001"
    assert item.barcode == "4313291212776"
    assert item.unit_weight == 1.5


def test_item_without_dates():
    item = ItemIn.model_validate(make_item(created_at=None, updated_at=None))

    assert item.created_at is None
    assert item.updated_at is None


def test_item_barcode_min_and_max():
    short = ItemIn.model_validate(make_item(barcode="12345678"))
    long = ItemIn.model_validate(make_item(barcode="12345678901234"))

    assert short.barcode == "12345678"
    assert long.barcode == "12345678901234"


def test_item_date_without_z():
    item = ItemIn.model_validate(make_item(created_at="2025-03-03T05:50:10"))

    assert item.created_at == "2025-03-03T05:50:10"


# Validation flow


def test_item_wrong_code():
    with pytest.raises(ValidationError) as error:
        ItemIn.model_validate(make_item(code="ITM-12345"))

    assert "ongeldige itemcode" in str(error.value)


def test_item_wrong_barcode():
    with pytest.raises(ValidationError) as error:
        ItemIn.model_validate(make_item(barcode="1234567"))

    assert "ongeldige barcode" in str(error.value)


def test_item_wrong_model_number():
    with pytest.raises(ValidationError) as error:
        ItemIn.model_validate(make_item(model_number="VS 10414"))

    assert "ongeldig modelnummer" in str(error.value)


def test_item_wrong_packaging_type():
    with pytest.raises(ValidationError) as error:
        ItemIn.model_validate(make_item(packaging_type="Case1"))

    assert "ongeldig verpakkingstype" in str(error.value)


def test_item_wrong_supplier_sku():
    with pytest.raises(ValidationError) as error:
        ItemIn.model_validate(make_item(supplier_sku="SKU-964229"))

    assert "ongeldige supplier SKU" in str(error.value)


def test_item_wrong_date():
    with pytest.raises(ValidationError):
        ItemIn.model_validate(make_item(created_at="qwerty"))


def test_item_empty_text():
    with pytest.raises(ValidationError) as error:
        ItemIn.model_validate(make_item(description="   "))

    assert "mag niet leeg zijn" in str(error.value)


def test_item_text_too_long():
    with pytest.raises(ValidationError):
        ItemIn.model_validate(make_item(description="q" * 256))


def test_item_number_zero():
    with pytest.raises(ValidationError):
        ItemIn.model_validate(make_item(case_size=0))


# Strict and extra fields


def test_item_extra_field():
    with pytest.raises(ValidationError):
        ItemIn.model_validate(make_item(qwerty="qwerty"))


def test_item_missing_field():
    data = make_item()
    del data["code"]

    with pytest.raises(ValidationError):
        ItemIn.model_validate(data)


def test_item_string_as_int():
    with pytest.raises(ValidationError):
        ItemIn.model_validate(make_item(id="5"))


def test_item_bool_as_int():
    with pytest.raises(ValidationError):
        ItemIn.model_validate(make_item(case_size=True))


def test_item_int_as_string():
    with pytest.raises(ValidationError):
        ItemIn.model_validate(make_item(description=123))