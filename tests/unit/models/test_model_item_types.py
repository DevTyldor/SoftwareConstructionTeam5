import pytest
from pydantic import ValidationError


from app.models.item_types import ItemTypeIn


def make_item_type(**changes):
    item_type = {
        "id": 1,
        "name": "Desktop",
        "description": "Computers",
    }
    item_type.update(changes)
    return item_type


# Happy flow


def test_valid_item_type():
    item_type = ItemTypeIn(**make_item_type())

    assert item_type.id == 1
    assert item_type.name == "Desktop"
    assert item_type.created_at is None
    assert item_type.updated_at is None


def test_valid_item_type_with_dates():
    item_type = ItemTypeIn(
        **make_item_type(
            created_at="2025-03-03T05:50:10Z",
            updated_at="2025-03-04T10:00:00+00:00",
        )
    )

    assert item_type.created_at == "2025-03-03T05:50:10Z"


@pytest.mark.parametrize(
    "name", ["Desktop", "Laptop 15 inch", "Type-1", "Café & Bar's"]
)
def test_valid_name(name):
    assert ItemTypeIn(**make_item_type(name=name)).name == name


@pytest.mark.parametrize("description", ["abcde", "Desktop computers"])
def test_valid_description(description):
    assert (
        ItemTypeIn(**make_item_type(description=description)).description
        == description
    )


# Validation flow


@pytest.mark.parametrize("name", ["Desktop!", "Desk@top", "Desk/top", "Desk_top"])
def test_invalid_name(name):
    with pytest.raises(ValidationError):
        ItemTypeIn(**make_item_type(name=name))


@pytest.mark.parametrize("description", ["a", "abcd"])
def test_invalid_description(description):
    with pytest.raises(ValidationError):
        ItemTypeIn(**make_item_type(description=description))


@pytest.mark.parametrize("field", ["name", "description"])
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        ItemTypeIn(**make_item_type(**{field: value}))


@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize(
    "value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025", ""]
)
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        ItemTypeIn(**make_item_type(**{field: value}))


@pytest.mark.parametrize("id_value", [0, -1])
def test_id_must_be_positive(id_value):
    with pytest.raises(ValidationError):
        ItemTypeIn(**make_item_type(id=id_value))


@pytest.mark.parametrize("field", ["name", "description"])
def test_text_too_long(field):
    with pytest.raises(ValidationError):
        ItemTypeIn(**make_item_type(**{field: "a" * 256}))


# Strict and extra fields


def test_id_as_string_not_allowed():
    with pytest.raises(ValidationError):
        ItemTypeIn(**make_item_type(id="5"))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        ItemTypeIn(**make_item_type(qwerty="x"))


@pytest.mark.parametrize("field", ["id", "name", "description"])
def test_missing_required_field(field):
    data = make_item_type()
    del data[field]

    with pytest.raises(ValidationError):
        ItemTypeIn(**data)