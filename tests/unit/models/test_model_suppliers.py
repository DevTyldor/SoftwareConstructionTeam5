import pytest
from pydantic import ValidationError

from app.models.suppliers import SupplierIn


def make_supplier(**changes):
    supplier = {
        "id": 1,
        "code": "SUP-0001",
        "name": "Test Supplier",
        "address": "Wijnhaven 107",
        "city": "Rotterdam",
        "zip_code": "3011 WN",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Jan de Vries",
        "phone_number": "010-1234567",
        "reference": "fresh meat private label",
    }
    supplier.update(changes)
    return supplier


# Happy flow

def test_valid_supplier():
    supplier = SupplierIn(**make_supplier())

    assert supplier.id == 1
    assert supplier.created_at is None
    assert supplier.updated_at is None


def test_valid_supplier_with_dates():
    supplier = SupplierIn(**make_supplier(
        created_at="2025-03-03T05:50:10Z",
        updated_at="2025-03-04T10:00:00+00:00",
    ))

    assert supplier.created_at == "2025-03-03T05:50:10Z"
    assert supplier.updated_at == "2025-03-04T10:00:00+00:00"


@pytest.mark.parametrize("code", ["SUP-0001", "SUP-1234", "SUP-10000"])
def test_valid_code(code):
    assert SupplierIn(**make_supplier(code=code)).code == code


@pytest.mark.parametrize("name", ["PepsiCo Nederland B.V. (Lay's)", "Café 123", "A/B, C + D"])
def test_valid_name(name):
    assert SupplierIn(**make_supplier(name=name)).name == name


@pytest.mark.parametrize("zip_code", ["1234AB", "1234 AB", "3011wn"])
def test_valid_zip_code(zip_code):
    assert SupplierIn(**make_supplier(zip_code=zip_code)).zip_code == zip_code


@pytest.mark.parametrize("name", ["Jan", "Anne-Marie", "O'Brien", "Jos\u00e9 \u00c9mile"])
def test_valid_contact_name(name):
    assert SupplierIn(**make_supplier(contact_name=name)).contact_name == name


@pytest.mark.parametrize("phone", ["010-1234567", "+31 10 123 4567", "(010) 12345678", "12345678", "12345678901234567890"])
def test_valid_phone(phone):
    assert SupplierIn(**make_supplier(phone_number=phone)).phone_number == phone


@pytest.mark.parametrize("reference", ["Lay's", "fresh meat private label", "Café-123"])
def test_valid_reference(reference):
    assert SupplierIn(**make_supplier(reference=reference)).reference == reference


# Validation flow

@pytest.mark.parametrize("code", ["SUP-123", "SUP1234", "sup-0001", "SUP-12AB", "SHP-0001", "SUP-0001A"])
def test_invalid_code(code):
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(code=code))


@pytest.mark.parametrize("field", ["name", "address", "city", "province", "country"])
def test_invalid_text(field):
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(**{field: "Test@"}))


@pytest.mark.parametrize("zip_code", ["123AB", "12345AB", "1234A", "ABCD12", "1234  AB", "1234-AB"])
def test_invalid_zip_code(zip_code):
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(zip_code=zip_code))


@pytest.mark.parametrize("name", ["Jan2", "Jan!", "Jan@Home", "123"])
def test_invalid_contact_name(name):
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(contact_name=name))


@pytest.mark.parametrize("reference", ["Test!", "Test@Home", "A/B", "Test_123", "Test."])
def test_invalid_reference(reference):
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(reference=reference))


@pytest.mark.parametrize("phone", [
    "1234567",
    "123-4567",
    "((((((((",
    "--------",
    "abcdefgh",
    "010-12345678901234567",
    "++31101234567",
])
def test_invalid_phone(phone):
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(phone_number=phone))


@pytest.mark.parametrize("field", [
    "code", "name", "address", "city", "zip_code", "province",
    "country", "contact_name", "phone_number", "reference", "created_at", "updated_at",
])
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(**{field: value}))


@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize("value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025"])
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        SupplierIn(**make_supplier(**{field: value}))


@pytest.mark.parametrize("id_value", [0, -1])
def test_id_must_be_positive(id_value):
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(id=id_value))


def test_name_too_long():
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(name="a" * 256))


# Strict and extra fields

def test_id_as_string_not_allowed():
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(id="5"))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        SupplierIn(**make_supplier(qwerty="x"))


@pytest.mark.parametrize("field", [
    "id", "code", "name", "address", "city", "zip_code", "province",
    "country", "contact_name", "phone_number", "reference",
])
def test_missing_required_field(field):
    data = make_supplier()
    del data[field]

    with pytest.raises(ValidationError):
        SupplierIn(**data)