import re
from datetime import datetime


from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class WarehouseBase(SQLModel):
    id: int = Field(gt=0)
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

    row_no: int | None = Field(default=None, primary_key=True)
    id_text: str | None = None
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

    # code: alleen letters, cijfers en - (bv. WDN-AMB)
    @field_validator("code")
    def check_code(cls, value):
        if not re.fullmatch(r"[A-Za-z0-9-]+", value):
            raise ValueError("ongeldige code")
        return value

    # postcode: 4 cijfers, optionele spatie, 2 letters (bv. 3446CK of 3446 CK)
    @field_validator("zip_code")
    def check_zip_code(cls, value):
        if not re.fullmatch(r"[0-9]{4}\s?[A-Za-z]{2}", value):
            raise ValueError("ongeldige postcode")
        return value

    # email: tekst@domein.extensie, zonder spaties (bv. naam@bedrijf.nl)
    @field_validator("contact_email")
    def check_email(cls, value):
        if not re.fullmatch(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", value):
            raise ValueError("ongeldig emailadres")
        return value

    # telefoon: optioneel +, daarna 8-20 tekens uit cijfers, spaties, ( ) en -
    # en minimaal 8 echte cijfers (spaties en tekens tellen niet mee)
    @field_validator("contact_phone")
    def check_phone(cls, value):
        if not re.fullmatch(r"\+?[0-9 ()-]{8,20}", value):
            raise ValueError("ongeldig telefoonnummer")
        if len(re.sub(r"[^0-9]", "", value)) < 8:
            raise ValueError("ongeldig telefoonnummer")
        return value

    # datum: geldige ISO 8601-tijd (bv. 2025-03-03T05:50:10Z); mag leeg zijn
    # "Z" wordt vervangen door "+00:00" omdat fromisoformat dat verwacht
    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
