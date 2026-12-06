import pytest
from pydantic import ValidationError

from app.models.clients import ClientIn


def make_client(**changes):
    client = {
        "id": 1,
        "name": "Test Client",
        "address": "Wijnhaven 107",
        "city": "Rotterdam",
        "zip_code": "3011 WN",
        "province": "Zuid-Holland",
        "country": "Netherlands",
        "contact_name": "Jan de Vries",
        "contact_phone": "010-1234567",
        "contact_email": "jan@example.com",
    }
    client.update(changes)
    return client


# Happy flow

def test_valid_client():
    client = ClientIn(**make_client())

    assert client.id == 1
    assert client.created_at is None
    assert client.updated_at is None


def test_valid_client_with_dates():
    client = ClientIn(**make_client(
        created_at="2025-03-03T05:50:10Z",
        updated_at="2025-03-04T10:00:00+00:00",
    ))

    assert client.created_at == "2025-03-03T05:50:10Z"


@pytest.mark.parametrize("zip_code", ["1234AB", "1234 AB", "3011wn"])
def test_valid_zip_code(zip_code):
    assert ClientIn(**make_client(zip_code=zip_code)).zip_code == zip_code


@pytest.mark.parametrize("name", ["Jan", "Anne-Marie", "O'Brien", "Jos\u00e9 \u00c9mile"])
def test_valid_contact_name(name):
    assert ClientIn(**make_client(contact_name=name)).contact_name == name


@pytest.mark.parametrize("phone", ["010-1234567", "+31 10 123 4567", "(010) 12345678", "12345678"])
def test_valid_phone(phone):
    assert ClientIn(**make_client(contact_phone=phone)).contact_phone == phone


# Validation flow

@pytest.mark.parametrize("zip_code", ["123AB", "12345AB", "1234A", "ABCD12", "1234  AB", "1234-AB"])
def test_invalid_zip_code(zip_code):
    with pytest.raises(ValidationError):
        ClientIn(**make_client(zip_code=zip_code))


@pytest.mark.parametrize("name", ["Jan2", "Jan!", "Jan@Home", "123"])
def test_invalid_contact_name(name):
    with pytest.raises(ValidationError):
        ClientIn(**make_client(contact_name=name))


@pytest.mark.parametrize("email", ["jan", "jan@", "@example.com", "jan@example", "jan @example.com", "jan@@example.com"])
def test_invalid_email(email):
    with pytest.raises(ValidationError):
        ClientIn(**make_client(contact_email=email))


@pytest.mark.parametrize("phone", [
    "1234567",
    "((((((((",
    "--------",
    "abcdefgh",
    "010-12345678901234567",
    "++31101234567",
])
def test_invalid_phone(phone):
    with pytest.raises(ValidationError):
        ClientIn(**make_client(contact_phone=phone))


@pytest.mark.parametrize("field", [
    "name", "address", "city", "zip_code", "province",
    "country", "contact_name", "contact_phone", "contact_email",
])
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        ClientIn(**make_client(**{field: value}))


@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize("value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025"])
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        ClientIn(**make_client(**{field: value}))


@pytest.mark.parametrize("id_value", [0, -1])
def test_id_must_be_positive(id_value):
    with pytest.raises(ValidationError):
        ClientIn(**make_client(id=id_value))


def test_name_too_long():
    with pytest.raises(ValidationError):
        ClientIn(**make_client(name="a" * 256))


# Strict and extra fields

def test_id_as_string_not_allowed():
    with pytest.raises(ValidationError):
        ClientIn(**make_client(id="5"))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        ClientIn(**make_client(qwerty="x"))


@pytest.mark.parametrize("field", [
    "id", "name", "address", "city", "zip_code", "province",
    "country", "contact_name", "contact_phone", "contact_email",
])
def test_missing_required_field(field):
    data = make_client()
    del data[field]

    with pytest.raises(ValidationError):
        ClientIn(**data)