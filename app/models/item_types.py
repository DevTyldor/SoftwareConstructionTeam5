import re
from datetime import datetime


from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class ItemTypeBase(SQLModel):
    id: int = Field(gt=0)
    name: str = Field(max_length=255)
    description: str = Field(max_length=255)


# Tabel in de database
class ItemType(ItemTypeBase, table=True):
    __tablename__ = "item_types"

    row_no: int | None = Field(default=None, primary_key=True)
    id_text: str | None = None
    created_at: str | None = None
    updated_at: str


# Body van POST en PUT
class ItemTypeIn(ItemTypeBase):
    # Geen extra velden en "5" is geen int
    model_config = ConfigDict(extra="forbid", strict=True)

    created_at: str | None = None
    updated_at: str | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    # naam: letters (ook met accenten), cijfers, spaties, &, - en '
    @field_validator("name")
    def check_name(cls, value):
        if not re.fullmatch(r"[A-Za-z0-9À-ÿ\s&\-']+", value):
            raise ValueError("ongeldige naam")
        return value

    # beschrijving: minimaal 5 tekens
    @field_validator("description")
    def check_description(cls, value):
        if len(value) < 5:
            raise ValueError("beschrijving moet minimaal 5 tekens bevatten")
        return value

    # datum: geldige ISO 8601-tijd (bv. 2025-08-01T15:30:26Z); mag leeg zijn
    # "Z" wordt vervangen door "+00:00" omdat fromisoformat dat verwacht
    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
