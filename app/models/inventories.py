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
