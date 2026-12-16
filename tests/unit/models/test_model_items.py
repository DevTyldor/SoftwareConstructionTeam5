import pytest
from pydantic import ValidationError


from app.models.items import ItemIn


def make_item(**changes):
    item = {
        "id": 1,
        "code": "ITM-000001",
        "description": "Test Item",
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
    }
    item.update(changes)
    return item


# Happy flow


def test_valid_item():
    item = ItemIn(**make_item())

    assert item.id == 1
    assert item.code == "ITM-000001"
    assert item.created_at is None
    assert item.updated_at is None


def test_valid_item_with_dates():
    item = ItemIn(
        **make_item(
            created_at="2025-03-03T05:50:10Z",
            updated_at="2025-03-04T10:00:00+00:00",
        )
    )

    assert item.created_at == "2025-03-03T05:50:10Z"


@pytest.mark.parametrize("code", ["ITM-000001", "ITM-999999"])
def test_valid_code(code):
    assert ItemIn(**make_item(code=code)).code == code


@pytest.mark.parametrize("barcode", ["12345678", "4313291212776", "12345678901234"])
def test_valid_barcode(barcode):
    assert ItemIn(**make_item(barcode=barcode)).barcode == barcode


@pytest.mark.parametrize("model_number", ["VS-10414", "abc123", "A-b-1"])
def test_valid_model_number(model_number):
    assert ItemIn(**make_item(model_number=model_number)).model_number == model_number


@pytest.mark.parametrize("packaging_type", ["Case", "box", "Pallet"])
def test_valid_packaging_type(packaging_type):
    assert (
        ItemIn(**make_item(packaging_type=packaging_type)).packaging_type
        == packaging_type
    )


@pytest.mark.parametrize("supplier_sku", ["SKU-0000001", "SKU-9642297"])
def test_valid_supplier_sku(supplier_sku):
    assert ItemIn(**make_item(supplier_sku=supplier_sku)).supplier_sku == supplier_sku


# Validation flow


@pytest.mark.parametrize(
    "code",
    [
        "itm-000001",
        "ITM-12345",
        "ITM-1234567",
        "ABC-000001",
        "ITM000001",
        "ITM-00000A",
    ],
)
def test_invalid_code(code):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(code=code))


@pytest.mark.parametrize(
    "barcode", ["1234567", "123456789012345", "4313291abc", "4313 2912", "-12345678"]
)
def test_invalid_barcode(barcode):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(barcode=barcode))


@pytest.mark.parametrize("model_number", ["VS 10414", "VS_10414", "VS!", "VS/10414"])
def test_invalid_model_number(model_number):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(model_number=model_number))


@pytest.mark.parametrize("packaging_type", ["Case1", "Big Case", "Case-Box", "Case!"])
def test_invalid_packaging_type(packaging_type):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(packaging_type=packaging_type))


@pytest.mark.parametrize(
    "supplier_sku", ["sku-9642297", "SKU-964229", "SKU-96422971", "SKU9642297"]
)
def test_invalid_supplier_sku(supplier_sku):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(supplier_sku=supplier_sku))


@pytest.mark.parametrize(
    "field",
    [
        "code",
        "description",
        "barcode",
        "model_number",
        "packaging_type",
        "supplier_sku",
    ],
)
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(**{field: value}))


@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize(
    "value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025", ""]
)
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        ItemIn(**make_item(**{field: value}))


@pytest.mark.parametrize(
    "field",
    ["id", "item_line_id", "item_group_id", "item_type_id", "supplier_id"],
)
@pytest.mark.parametrize("value", [0, -1])
def test_id_must_be_positive(field, value):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(**{field: value}))


@pytest.mark.parametrize(
    "field", ["commodity_code", "min_purchase_qty", "case_size", "order_multiple"]
)
@pytest.mark.parametrize("value", [0, -1])
def test_number_must_be_positive(field, value):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(**{field: value}))


@pytest.mark.parametrize("value", [0.0, -1.5])
def test_unit_weight_must_be_positive(value):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(unit_weight=value))


@pytest.mark.parametrize("field", ["description", "model_number", "packaging_type"])
def test_text_too_long(field):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(**{field: "a" * 256}))


# Strict and extra fields


@pytest.mark.parametrize(
    "field",
    ["id", "item_line_id", "item_group_id", "item_type_id", "supplier_id"],
)
def test_id_as_string_not_allowed(field):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(**{field: "5"}))


@pytest.mark.parametrize(
    "field",
    [
        "commodity_code",
        "unit_weight",
        "min_purchase_qty",
        "case_size",
        "order_multiple",
    ],
)
def test_number_as_string_not_allowed(field):
    with pytest.raises(ValidationError):
        ItemIn(**make_item(**{field: "5"}))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        ItemIn(**make_item(qwerty="x"))


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "code",
        "description",
        "barcode",
        "model_number",
        "commodity_code",
        "unit_weight",
        "item_line_id",
        "item_group_id",
        "item_type_id",
        "min_purchase_qty",
        "case_size",
        "packaging_type",
        "order_multiple",
        "supplier_id",
        "supplier_sku",
    ],
)
def test_missing_required_field(field):
    data = make_item()
    del data[field]

    with pytest.raises(ValidationError):
        ItemIn(**data)