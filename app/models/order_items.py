from pydantic import ConfigDict
from sqlmodel import Field, SQLModel


# tabel in de database
class OrderItem(SQLModel, table=True):
    __tablename__ = "order_items"

    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id", index=True, gt=0)
    item_id: int = Field(foreign_key="items.id", gt=0)
    amount: int = Field(gt=0)
    unit_price: float | None = Field(default=None, gt=0)


# body van PUT /orders/{id}/items
class OrderItemIn(SQLModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    item_id: int = Field(gt=0)
    amount: int = Field(gt=0)
    unit_price: float | None = Field(default=None, gt=0)