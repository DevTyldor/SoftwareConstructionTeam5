import re
from datetime import datetime


from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class SupplierBase(SQLModel):
    id: int = Field(primary_key=True, gt=0)
    code: str = Field(max_length=255)
    name: str = Field(max_length=255)
    address: str = Field(max_length=255)
    city: str = Field(max_length=255)
    zip_code: str = Field(max_length=255)
    province: str = Field(max_length=255)
    country: str = Field(max_length=255)
    contact_name: str = Field(max_length=255)
    phone_number: str = Field(max_length=255)
    reference: str = Field(max_length=255)


# Tabel in de database
class Supplier(SupplierBase, table=True):
    __tablename__ = "suppliers"

    created_at: str | None = None
    updated_at: str


# Body van POST en PUT
class SupplierIn(SupplierBase):
    model_config = ConfigDict(extra="forbid", strict=True)

    created_at: str | None = None
    updated_at: str | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    # suppliercode: "SUP-" gevolgd door minimaal 4 cijfers (bv. SUP-0001 of SUP-10000)
    @field_validator("code")
    def check_code(cls, value):
        if not re.fullmatch(r"SUP-\d{4,}", value):
            raise ValueError("ongeldige suppliercode")
        return value

    # tekstvelden: letters (ook met accenten), cijfers, spaties en . , ( ) / - + '
    # (bv. "PepsiCo Nederland B.V. (Lay's)")
    @field_validator("name", "address", "city", "province", "country")
    def check_text(cls, value):
        if not re.fullmatch(r"[A-Za-zÀ-ÿ0-9\s\.\,\(\)\/\-\+']+", value):
            raise ValueError("ongeldige tekst")
        return value

    # postcode: 4 cijfers, optionele spatie, 2 letters (bv. 1234AB of 1234 AB)
    @field_validator("zip_code")
    def check_zip_code(cls, value):
        if not re.fullmatch(r"[0-9]{4}\s?[A-Za-z]{2}", value):
            raise ValueError("ongeldige postcode")
        return value

    # contactnaam: alleen letters (ook met accenten), spaties, - en '
    @field_validator("contact_name")
    def check_contact_name(cls, value):
        if not re.fullmatch(r"[A-Za-zÀ-ÿ\s\-\']+", value):
            raise ValueError("ongeldige contactnaam")
        return value

    # telefoon: optioneel +, daarna 8-20 tekens uit cijfers, spaties, ( ) en -
    # en minimaal 8 echte cijfers (spaties en tekens tellen niet mee)
    @field_validator("phone_number")
    def check_phone_number(cls, value):
        if not re.fullmatch(r"\+?[0-9()\-\s]{8,20}", value):
            raise ValueError("ongeldig telefoonnummer")
        if len(re.sub(r"[^0-9]", "", value)) < 8:
            raise ValueError("ongeldig telefoonnummer")
        return value

    # referentie: letters (ook met accenten), cijfers, spaties, - en '
    # (bv. "Lay's" of "fresh meat private label")
    @field_validator("reference")
    def check_reference(cls, value):
        if not re.fullmatch(r"[A-Za-zÀ-ÿ0-9\s\-']+", value):
            raise ValueError("ongeldige referentie")
        return value

    # datum: geldige ISO 8601-tijd (bv. 2026-05-09T04:44:30Z); mag leeg zijn
    # "Z" wordt vervangen door "+00:00" omdat fromisoformat dat verwacht
    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
