from pydantic import ConfigDict
from sqlmodel import Field, SQLModel


# tabel in de database
class TransferItem(SQLModel, table=True):
    __tablename__ = "transfer_items"

    id: int | None = Field(default=None, primary_key=True)
    transfer_id: int = Field(foreign_key="transfers.id", index=True, gt=0)
    item_id: int = Field(foreign_key="items.id", gt=0)
    amount: int = Field(gt=0)


# body van PUT /transfers/{id}/items
class TransferItemIn(SQLModel):
    # geen extra velden en "5" is geen int
    model_config = ConfigDict(extra="forbid", strict=True)

    item_id: int = Field(gt=0)
    amount: int = Field(gt=0)