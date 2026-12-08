import re
from datetime import datetime


from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class LocationBase(SQLModel):
    id: int = Field(gt=0)
    warehouse_id: int = Field(gt=0)
    code: str = Field(max_length=255)
    name: str = Field(max_length=255)


# Tabel in de database
class Location(LocationBase, table=True):
    __tablename__ = "locations"

    row_no: int | None = Field(default=None, primary_key=True)
    id_text: str | None = None
    created_at: str
    updated_at: str


# Body van POST en PUT
class LocationIn(LocationBase):
    model_config = ConfigDict(extra="forbid", strict=True)

    created_at: str | None = None
    updated_at: str | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    # locatiecode: magazijn-type-zone+gang-rek-bak, bv. VGH-AMB-B12-R6-B7
    # 3 letters - 3 letters - zone A-D + gang 01-12 - rek R1-R6 - bak B1-B8
    @field_validator("code")
    def check_code(cls, value):
        if not re.fullmatch(
            r"[A-Z]{3}-[A-Z]{3}-[A-D](?:0[1-9]|1[0-2])-R[1-6]-B[1-8]",
            value,
        ):
            raise ValueError("ongeldige locatiecode")
        return value

    # locatienaam: bv. "Zone B Aisle 12 Rack 6 Bin 7"
    # zone A-D, gang 1-12 (zonder voorloopnul), rek 1-6, bak 1-8
    @field_validator("name")
    def check_name(cls, value):
        if not re.fullmatch(
            r"Zone [A-D] Aisle (?:[1-9]|1[0-2]) Rack [1-6] Bin [1-8]",
            value,
        ):
            raise ValueError("ongeldige locatienaam")
        return value

    # datum: geldige ISO 8601-tijd (bv. 2024-12-08T10:37:19Z); mag leeg zijn
    # "Z" wordt vervangen door "+00:00" omdat fromisoformat dat verwacht
    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
