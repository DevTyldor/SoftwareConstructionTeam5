import pytest
from pydantic import ValidationError


from app.models.warehouses import WarehouseIn


def make_warehouse(**changes):
    warehouse = {
        "id": 1,
        "code": "WDN-AMB",
        "name": "Test Warehouse",
        "address": "Wijnhaven 107",
        "city": "Rotterdam",
        "zip_code": "3011 WN",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Jan de Vries",
        "contact_phone": "010-1234567",
        "contact_email": "jan@example.com",
    }
    warehouse.update(changes)
    return warehouse


# Happy flow


def test_valid_warehouse():
    warehouse = WarehouseIn(**make_warehouse())

    assert warehouse.id == 1
    assert warehouse.code == "WDN-AMB"
    assert warehouse.created_at is None
    assert warehouse.updated_at is None


def test_valid_warehouse_with_dates():
    warehouse = WarehouseIn(
        **make_warehouse(
            created_at="2025-03-03T05:50:10Z",
            updated_at="2025-03-04T10:00:00+00:00",
        )
    )

    assert warehouse.created_at == "2025-03-03T05:50:10Z"


@pytest.mark.parametrize("code", ["WDN-AMB", "abc123", "A-b-1"])
def test_valid_code(code):
    assert WarehouseIn(**make_warehouse(code=code)).code == code


@pytest.mark.parametrize("zip_code", ["1234AB", "1234 AB", "3011wn"])
def test_valid_zip_code(zip_code):
    assert WarehouseIn(**make_warehouse(zip_code=zip_code)).zip_code == zip_code


@pytest.mark.parametrize(
    "phone", ["010-1234567", "+31 10 123 4567", "(010) 12345678", "12345678"]
)
def test_valid_phone(phone):
    assert WarehouseIn(**make_warehouse(contact_phone=phone)).contact_phone == phone


# Validation flow


@pytest.mark.parametrize("code", ["WDN AMB", "WDN_AMB", "WDN!", "WDN/AMB"])
def test_invalid_code(code):
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(code=code))


@pytest.mark.parametrize(
    "zip_code", ["123AB", "12345AB", "1234A", "ABCD12", "1234  AB", "1234-AB"]
)
def test_invalid_zip_code(zip_code):
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(zip_code=zip_code))


@pytest.mark.parametrize(
    "email",
    [
        "jan",
        "jan@",
        "@example.com",
        "jan@example",
        "jan @example.com",
        "jan@@example.com",
    ],
)
def test_invalid_email(email):
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(contact_email=email))


@pytest.mark.parametrize(
    "phone",
    [
        "1234567",
        "((((((((",
        "--------",
        "abcdefgh",
        "010-12345678901234567",
        "++31101234567",
    ],
)
def test_invalid_phone(phone):
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(contact_phone=phone))


@pytest.mark.parametrize(
    "field",
    [
        "code",
        "name",
        "address",
        "city",
        "zip_code",
        "province",
        "country",
        "contact_name",
        "contact_phone",
        "contact_email",
    ],
)
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(**{field: value}))


@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize("value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025"])
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        WarehouseIn(**make_warehouse(**{field: value}))


@pytest.mark.parametrize("id_value", [0, -1])
def test_id_must_be_positive(id_value):
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(id=id_value))


def test_name_too_long():
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(name="a" * 256))


# Strict and extra fields


def test_id_as_string_not_allowed():
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(id="5"))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        WarehouseIn(**make_warehouse(qwerty="x"))


@pytest.mark.parametrize(
    "field",
    [
        "id",
        "code",
        "name",
        "address",
        "city",
        "zip_code",
        "province",
        "country",
        "contact_name",
        "contact_phone",
        "contact_email",
    ],
)
def test_missing_required_field(field):
    data = make_warehouse()
    del data[field]

    with pytest.raises(ValidationError):
        WarehouseIn(**data)
