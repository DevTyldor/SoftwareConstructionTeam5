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


def failed_fields(exc_info) -> set[str]:
    return {str(err["loc"][0]) for err in exc_info.value.errors() if err["loc"]}


def assert_fails(field, **changes):
    with pytest.raises(ValidationError) as exc:
        LocationIn(**make_location(**changes))
    assert field in failed_fields(exc)


# ---------- Valid ----------
def test_valid_location():
    location = LocationIn(**make_location())

    assert location.id == 1
    assert location.code == "VGH-AMB-B12-R6-B7"
    assert location.created_at is None
    assert location.updated_at is None


@pytest.mark.parametrize(
    "code, name",
    [
        ("VGH-AMB-A01-R1-B1", "Zone A Aisle 1 Rack 1 Bin 1"),
        ("VGH-AMB-D12-R6-B8", "Zone D Aisle 12 Rack 6 Bin 8"),
    ],
)
def test_valid_boundaries(code, name):
    location = LocationIn(**make_location(code=code, name=name))
    assert location.code == code
    assert location.name == name


@pytest.mark.parametrize("date", ["2024-12-08T10:37:19Z", "2024-12-08T10:37:19+00:00"])
def test_valid_dates(date):
    location = LocationIn(**make_location(created_at=date, updated_at=date))
    assert location.created_at == date


# ---------- ids ----------
@pytest.mark.parametrize("field", ["id", "warehouse_id"])
@pytest.mark.parametrize("value", [0, "1"])
def test_invalid_ids(field, value):
    assert_fails(field, **{field: value})


# ---------- code ----------
@pytest.mark.parametrize(
    "code",
    [
        "",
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
    assert_fails("code", code=code)


# ---------- name ----------
@pytest.mark.parametrize(
    "name",
    [
        "",
        "Zone B Aisle 12 Rack 6 Bin 7 - Test location",
        "zone b aisle 12 rack 6 bin 7",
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
    assert_fails("name", name=name)


# ---------- dates ----------
@pytest.mark.parametrize("field", ["created_at", "updated_at"])
@pytest.mark.parametrize("value", ["not-a-date", "2024-13-45T10:37:19Z", "", 20241208])
def test_invalid_dates(field, value):
    assert_fails(field, **{field: value})


# ---------- required and extra fields ----------
@pytest.mark.parametrize("field", ["id", "warehouse_id", "code", "name"])
def test_missing_required_field(field):
    data = make_location()
    del data[field]
    with pytest.raises(ValidationError) as exc:
        LocationIn(**data)
    assert field in failed_fields(exc)


def test_extra_fields_are_forbidden():
    assert_fails("color", color="red")
