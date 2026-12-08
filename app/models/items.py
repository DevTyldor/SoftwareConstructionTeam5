import re
from datetime import datetime


from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class ItemBase(SQLModel):
    id: int = Field(gt=0)
    code: str = Field(max_length=255)
    description: str = Field(max_length=255)
    barcode: str = Field(max_length=255)
    model_number: str = Field(max_length=255)
    commodity_code: int = Field(gt=0)
    unit_weight: float = Field(gt=0)
    item_line_id: int = Field(foreign_key="item_lines.id", gt=0)
    item_group_id: int = Field(gt=0)
    item_type_id: int = Field(gt=0)
    min_purchase_qty: int = Field(gt=0)
    case_size: int = Field(gt=0)
    packaging_type: str = Field(max_length=255)
    order_multiple: int = Field(gt=0)
    supplier_id: int = Field(foreign_key="suppliers.id", gt=0)
    supplier_sku: str = Field(max_length=255)


# Tabel in de database
class Item(ItemBase, table=True):
    __tablename__ = "items"

    row_no: int | None = Field(default=None, primary_key=True)
    unit_weight_text: str | None = None
    created_at: str | None = None
    updated_at: str


# Body van POST en PUT
class ItemIn(ItemBase):
    # Geen extra velden en "5" is geen int
    model_config = ConfigDict(extra="forbid", strict=True)

    created_at: str | None = None
    updated_at: str | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    # itemcode: "ITM-" gevolgd door precies 6 cijfers (bv. ITM-000001)
    @field_validator("code")
    def check_code(cls, value):
        if not re.fullmatch(r"ITM-\d{6}", value):
            raise ValueError("ongeldige itemcode")
        return value

    # barcode: alleen cijfers, 8 tot 14 stuks (bv. 4313291212776)
    @field_validator("barcode")
    def check_barcode(cls, value):
        if not re.fullmatch(r"\d{8,14}", value):
            raise ValueError("ongeldige barcode")
        return value

    # modelnummer: letters, cijfers en - (bv. VS-10414)
    @field_validator("model_number")
    def check_model_number(cls, value):
        if not re.fullmatch(r"[A-Za-z0-9\-]+", value):
            raise ValueError("ongeldig modelnummer")
        return value

    # verpakkingstype: alleen letters (bv. Case)
    @field_validator("packaging_type")
    def check_packaging_type(cls, value):
        if not re.fullmatch(r"[A-Za-z]+", value):
            raise ValueError("ongeldig verpakkingstype")
        return value

    # supplier SKU: "SKU-" gevolgd door precies 7 cijfers (bv. SKU-9642297)
    @field_validator("supplier_sku")
    def check_supplier_sku(cls, value):
        if not re.fullmatch(r"SKU-\d{7}", value):
            raise ValueError("ongeldige supplier SKU")
        return value

    # datum: geldige ISO 8601-tijd (bv. 2025-12-04T08:02:10Z); mag leeg zijn
    # "Z" wordt vervangen door "+00:00" omdat fromisoformat dat verwacht
    @field_validator("created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
