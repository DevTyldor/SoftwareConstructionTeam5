import re
from datetime import datetime


from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel


class OrderBase(SQLModel):
    id: int = Field(primary_key=True, gt=0)
    client_id: int = Field(gt=0)
    order_date: str = Field(max_length=255)
    request_date: str = Field(max_length=255)
    reference: str = Field(max_length=255)
    customer_po_number: str = Field(max_length=255)
    order_status: str = Field(max_length=255)
    shipping_notes: str | None = Field(default=None, max_length=255)
    warehouse_id: int = Field(gt=0)
    ship_to_client_id: int = Field(gt=0)
    bill_to_client_id: int = Field(gt=0)


# tabel in de database
class Order(OrderBase, table=True):
    __tablename__ = "orders"

    id_text: str | None = None
    created_at: str
    updated_at: str


# body van POST en PUT
class OrderIn(OrderBase):
    # geen extra velden en "5" is geen int
    model_config = ConfigDict(extra="forbid", strict=True)

    shipping_notes: str | None = Field(max_length=255)
    created_at: str | None = None
    updated_at: str | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    # referentie en klant-PO-nummer: alleen letters, cijfers en -
    @field_validator("reference", "customer_po_number")
    def check_code(cls, value):
        if not re.fullmatch(r"[A-Za-z0-9-]+", value):
            raise ValueError("mag alleen letters, cijfers en - bevatten")
        return value

    # orderstatus: moet exact Pending, Shipped of Delivered zijn
    @field_validator("order_status")
    def check_status(cls, value):
        if value not in ["Pending", "Shipped", "Delivered"]:
            raise ValueError("moet Pending, Shipped of Delivered zijn")
        return value

    # datum: geldige ISO 8601-tijd (bv. 2025-03-03T05:50:10Z)
    # created_at en updated_at mogen leeg zijn
    # "Z" wordt vervangen door "+00:00" omdat fromisoformat dat verwacht
    @field_validator("order_date", "request_date", "created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value


class OrderItem(SQLModel, table=True):
    __tablename__ = "order_items"

    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(index=True)
    item_id: int = Field(foreign_key="items.id")
    amount: int
    unit_price: float | None = None


# body van PUT /orders/{id}/items
class OrderItemIn(SQLModel):
    model_config = ConfigDict(strict=True)

    item_id: int
    amount: int
    unit_price: float | None = None
