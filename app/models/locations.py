import re
from datetime import datetime

from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class LocationBase(SQLModel):
    id: int = Field(primary_key=True, gt=0)
    warehouse_id: int = Field(foreign_key="warehouses.id", gt=0)
    code: str = Field(max_length=255)
    name: str = Field(max_length=255)


# Tabel in de database
class Location(LocationBase, table=True):
    __tablename__ = "locations"

    created_at: str
    updated_at: str


# Body van POST en PUT
class LocationIn(LocationBase):
    # Geen extra velden en "5" is geen int
    model_config = ConfigDict(extra="forbid", strict=True)

    created_at: str | None = None
    updated_at: str | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    @field_validator("code")
    def check_code(cls, value):
        if not re.fullmatch(
            r"[A-Z]{3}-[A-Z]{3}-[A-D]-(?:[1-9]|1[0-2])-R[1-6]-B[1-8]",
            value,
    ):
            raise ValueError("ongeldige locatiecode")
        return value

    @field_validator("name")
    def check_name(cls, value):
        if not re.fullmatch(
            r"Zone [A-Z] Aisle \d+ Rack \d+ Bin \d+",
            value,
        ):
            raise ValueError("ongeldige locatienaam")
        return value

    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value