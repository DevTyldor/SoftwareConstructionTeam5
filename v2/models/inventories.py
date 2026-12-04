from sqlmodel import Field, SQLModel


# alleen nodig voor PUT /orders/{id}/items
class Inventory(SQLModel, table=True):
    __tablename__ = "inventories"

    item_id: int = Field(primary_key=True)
    location_id: int = Field(primary_key=True)
    quantity_on_hand: int
    quantity_expected: int
    quantity_ordered: int
    quantity_allocated: int
    created_at: str
    updated_at: str
