import re
from datetime import datetime

from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class TransferBase(SQLModel):
    id: int = Field(primary_key=True, gt=0)
    reference: str = Field(max_length=255)
    from_location_id: int = Field(foreign_key="locations.id", gt=0)
    to_location_id: int = Field(foreign_key="locations.id", gt=0)
    transfer_status: str = Field(max_length=255)


# Tabel in de database
class Transfer(TransferBase, table=True):
    __tablename__ = "transfers"

    created_at: str
    updated_at: str


# Body van POST en PUT
class TransferIn(TransferBase):
    model_config = ConfigDict(extra="forbid", strict=True)

    created_at: str | None = None
    updated_at: str | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    @field_validator("reference")
    def check_reference(cls, value):
        if not re.fullmatch(r"TRF-\d{6}", value):
            raise ValueError("ongeldige transferreferentie")
        return value

    @field_validator("transfer_status")
    def check_status(cls, value):
        if value not in ["Scheduled", "Processed"]:
            raise ValueError("moet Scheduled of Processed zijn")
        return value

    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value