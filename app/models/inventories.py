from pydantic import ConfigDict
from sqlmodel import Field, SQLModel


# alleen nodig voor PUT /orders/{id}/items
class Inventory(SQLModel, table=True):
    __tablename__ = "inventories"

    item_id: int = Field(primary_key=True)
    location_id: int = Field(primary_key=True)
    quantity_on_hand: int
    quantity_expected: int | None = None
    quantity_ordered: int | None = None
    quantity_allocated: int | None = None
    created_at: str
    updated_at: str


# body van POST /inventories
class InventoryIn(SQLModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    item_id: int = Field(gt=0)
    location_id: int = Field(gt=0)
    quantity_on_hand: int = Field(ge=0)
    quantity_expected: int | None = Field(default=None, ge=0)
    quantity_ordered: int | None = Field(default=None, ge=0)
    quantity_allocated: int | None = Field(default=None, ge=0)
    created_at: str | None = None
    updated_at: str | None = None
