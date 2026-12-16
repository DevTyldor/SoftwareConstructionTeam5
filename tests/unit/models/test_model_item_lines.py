import pytest
from pydantic import ValidationError


from app.models.item_lines import ItemLineIn


def make_item_line(**changes):
    item_line = {
        "id": 1,
        "name": "Electronics",
        "description": "Electronic devices and accessories",
    }
    item_line.update(changes)
    return item_line


# Happy flow


def test_valid_item_line():
    item_line = ItemLineIn(**make_item_line())

    assert item_line.id == 1
    assert item_line.name == "Electronics"
    assert item_line.created_at is None
    assert item_line.updated_at is None


def test_valid_item_line_with_dates():
    item_line = ItemLineIn(
        **make_item_line(
            created_at="2025-03-03T05:50:10Z",
            updated_at="2025-03-04T10:00:00+00:00",
        )
    )

    assert item_line.created_at == "2025-03-03T05:50:10Z"


@pytest.mark.parametrize(
    "name",
    ["Electronics", "Home Appliances", "Line-2", "Tools, Hardware & Parts", "Café's"],
)
def test_valid_name(name):
    assert ItemLineIn(**make_item_line(name=name)).name == name


@pytest.mark.parametrize("description", ["abcde", "Electronic devices and accessories"])
def test_valid_description(description):
    assert (
        ItemLineIn(**make_item_line(description=description)).description
        == description
    )


# Validation flow


@pytest.mark.parametrize(
    "name", ["Electronics!", "Elec@tronics", "Elec/tronics", "Elec_tronics", "Elec.tronics"]
)
def test_invalid_name(name):
    with pytest.raises(ValidationError):
        ItemLineIn(**make_item_line(name=name))


@pytest.mark.parametrize("description", ["a", "abcd"])
def test_invalid_description(description):
    with pytest.raises(ValidationError):
        ItemLineIn(**make_item_line(description=description))


@pytest.mark.parametrize("field", ["name", "description"])
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        ItemLineIn(**make_item_line(**{field: value}))


@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize(
    "value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025", ""]
)
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        ItemLineIn(**make_item_line(**{field: value}))


@pytest.mark.parametrize("id_value", [0, -1])
def test_id_must_be_positive(id_value):
    with pytest.raises(ValidationError):
        ItemLineIn(**make_item_line(id=id_value))


@pytest.mark.parametrize("field", ["name", "description"])
def test_text_too_long(field):
    with pytest.raises(ValidationError):
        ItemLineIn(**make_item_line(**{field: "a" * 256}))


# Strict and extra fields


def test_id_as_string_not_allowed():
    with pytest.raises(ValidationError):
        ItemLineIn(**make_item_line(id="5"))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        ItemLineIn(**make_item_line(qwerty="x"))


@pytest.mark.parametrize("field", ["id", "name", "description"])
def test_missing_required_field(field):
    data = make_item_line()
    del data[field]

    with pytest.raises(ValidationError):
        ItemLineIn(**data)