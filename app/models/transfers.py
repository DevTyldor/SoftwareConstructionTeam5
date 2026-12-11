import re
from datetime import datetime


from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel

from app.models.transfer_items import TransferItemIn


class TransferBase(SQLModel):
    id: int = Field(gt=0)
    reference: str = Field(max_length=255)
    from_location_id: int = Field(gt=0)
    to_location_id: int = Field(gt=0)
    transfer_status: str = Field(max_length=255)


# Tabel in de database
class Transfer(TransferBase, table=True):
    __tablename__ = "transfers"

    row_no: int | None = Field(default=None, primary_key=True)
    created_at: str | None = None
    updated_at: str


# Body van POST en PUT
class TransferIn(TransferBase):
    model_config = ConfigDict(extra="forbid", strict=True)

    # bij POST zet de api zelf Scheduled, dus niet verplicht
    transfer_status: str | None = Field(default=None, max_length=255)
    created_at: str | None = None
    updated_at: str | None = None
    items: list[TransferItemIn] | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    # referentie: "TRF-" gevolgd door precies 6 cijfers (bv. TRF-000001)
    @field_validator("reference")
    def check_reference(cls, value):
        if not re.fullmatch(r"TRF-\d{6}", value):
            raise ValueError("ongeldige transferreferentie")
        return value

    # status: moet exact Scheduled of Processed zijn
    @field_validator("transfer_status")
    def check_status(cls, value):
        if value is not None and value not in ["Scheduled", "Processed"]:
            raise ValueError("moet Scheduled of Processed zijn")
        return value

    # datum: geldige ISO 8601-tijd (bv. 2024-04-29T10:04:19Z); mag leeg zijn
    # "Z" wordt vervangen door "+00:00" omdat fromisoformat dat verwacht
    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
