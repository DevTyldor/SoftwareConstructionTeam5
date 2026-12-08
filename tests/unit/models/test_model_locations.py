import pytest
from pydantic import ValidationError

from app.models.locations import LocationIn


def make_location(**changes):
    location = {
        "id": 1,
        "warehouse_id": 1,
        "code": "VGH-AMB-B12-R6-B7",
        "name": "Zone B Aisle 12 Rack 6 Bin 7",
    }
    location.update(changes)
    return location


# Happy flow


def test_valid_location():
    location = LocationIn(**make_location())

    assert location.id == 1
    assert location.created_at is None
    assert location.updated_at is None


def test_valid_location_with_dates():
    location = LocationIn(
        **make_location(
            created_at="2025-03-03T05:50:10Z",
            updated_at="2025-03-04T10:00:00+00:00",
        )
    )

    assert location.created_at == "2025-03-03T05:50:10Z"


@pytest.mark.parametrize("code", ["VGH-AMB-A01-R1-B1", "VGH-AMB-D12-R6-B8"])
def test_valid_code(code):
    assert LocationIn(**make_location(code=code)).code == code


@pytest.mark.parametrize(
    "name", ["Zone A Aisle 1 Rack 1 Bin 1", "Zone D Aisle 12 Rack 6 Bin 8"]
)
def test_valid_name(name):
    assert LocationIn(**make_location(name=name)).name == name


# Validation flow


@pytest.mark.parametrize(
    "code",
    [
        "vgh-amb-b12-r6-b7",
        "VG-AMB-B12-R6-B7",
        "VGH-AMB-E12-R6-B7",
        "VGH-AMB-B00-R6-B7",
        "VGH-AMB-B13-R6-B7",
        "VGH-AMB-B1-R6-B7",
        "VGH-AMB-B12-R7-B7",
        "VGH-AMB-B12-R6-B9",
        "VGH-AMB-B12-R6-B7 ",
        "VGH_AMB_B12_R6_B7",
    ],
)
def test_invalid_code(code):
    with pytest.raises(ValidationError):
        LocationIn(**make_location(code=code))


@pytest.mark.parametrize(
    "name",
    [
        "zone b aisle 12 rack 6 bin 7",
        "Zone B Aisle 12 Rack 6 Bin 7 - Test location",
        "Zone E Aisle 12 Rack 6 Bin 7",
        "Zone B Aisle 0 Rack 6 Bin 7",
        "Zone B Aisle 13 Rack 6 Bin 7",
        "Zone B Aisle 01 Rack 6 Bin 7",
        "Zone B Aisle 12 Rack 7 Bin 7",
        "Zone B Aisle 12 Rack 6 Bin 9",
        "Zone B Aisle 12 Rack 6",
    ],
)
def test_invalid_name(name):
    with pytest.raises(ValidationError):
        LocationIn(**make_location(name=name))


@pytest.mark.parametrize("field", ["code", "name"])
@pytest.mark.parametrize("value", ["", "   "])
def test_empty_string_not_allowed(field, value):
    with pytest.raises(ValidationError):
        LocationIn(**make_location(**{field: value}))


@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize(
    "value", ["geen datum", "2025-13-01T00:00:00Z", "03-03-2025", ""]
)
def test_invalid_date(field, value):
    with pytest.raises((ValidationError, ValueError)):
        LocationIn(**make_location(**{field: value}))


@pytest.mark.parametrize("field", ["id", "warehouse_id"])
@pytest.mark.parametrize("value", [0, -1])
def test_id_must_be_positive(field, value):
    with pytest.raises(ValidationError):
        LocationIn(**make_location(**{field: value}))


# Strict and extra fields


@pytest.mark.parametrize("field", ["id", "warehouse_id"])
def test_id_as_string_not_allowed(field):
    with pytest.raises(ValidationError):
        LocationIn(**make_location(**{field: "5"}))


def test_extra_field_not_allowed():
    with pytest.raises(ValidationError):
        LocationIn(**make_location(qwerty="x"))


@pytest.mark.parametrize("field", ["id", "warehouse_id", "code", "name"])
def test_missing_required_field(field):
    data = make_location()
    del data[field]

    with pytest.raises(ValidationError):
        LocationIn(**data)
