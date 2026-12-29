from pydantic import ConfigDict
from sqlmodel import Field, SQLModel


# tabel in de database
class ShipmentItem(SQLModel, table=True):
    __tablename__ = "shipment_items"

    id: int | None = Field(default=None, primary_key=True)
    shipment_id: int = Field(foreign_key="shipments.id", index=True, gt=0)
    item_id: int = Field(foreign_key="items.id", gt=0)
    amount: int = Field(gt=0)


# body van PUT /shipments/{id}/items
class ShipmentItemIn(SQLModel):
    # geen extra velden en "5" is geen int
    model_config = ConfigDict(extra="forbid", strict=True)

    item_id: int = Field(gt=0)
    amount: int = Field(gt=0)
    
# body van POST/PUT /shipment_items
class ShipmentItemRowIn(SQLModel):
    # geen extra velden en "5" is geen int
    model_config = ConfigDict(extra="forbid", strict=True)

    shipment_id: int = Field(gt=0)
    item_id: int = Field(gt=0)
    amount: int = Field(gt=0)