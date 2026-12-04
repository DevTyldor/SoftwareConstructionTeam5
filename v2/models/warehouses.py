import re
from datetime import datetime

from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class WarehouseBase(SQLModel):
    id: int = Field(primary_key=True, gt=0)
    code: str = Field(max_length=255)
    name: str = Field(max_length=255)
    address: str = Field(max_length=255)
    city: str = Field(max_length=255)
    zip_code: str = Field(max_length=255)
    province: str = Field(max_length=255)
    country: str = Field(max_length=255)
    contact_name: str = Field(max_length=255)
    contact_phone: str = Field(max_length=255)
    contact_email: str = Field(max_length=255)



# tabel in de database
class Warehouse(WarehouseBase, table=True):
    __tablename__ = "warehouses"

    created_at: str
    updated_at: str


# body van POST en PUT
class WarehouseIn(WarehouseBase):
    # geen extra velden en "5" is geen int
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
        if not re.fullmatch(r"[A-Za-z0-9-]+", value):
            raise ValueError("ongeldige code")
        return value

    @field_validator("zip_code")
    def check_zip_code(cls, value):
        if not re.fullmatch(r"[0-9]{4}\s?[A-Za-z]{2}", value):
            raise ValueError("ongeldige postcode")
        return value

    @field_validator("contact_email")
    def check_email(cls, value):
        if not re.fullmatch(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", value):
            raise ValueError("ongeldig emailadres")
        return value

    @field_validator("contact_phone")
    def check_phone(cls, value):
        if not re.fullmatch(r"\+?[0-9 ()-]{8,20}", value):
            raise ValueError("ongeldig telefoonnummer")
        if len(re.sub(r"[^0-9]", "", value)) < 8:
            raise ValueError("ongeldig telefoonnummer")
        return value

    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
