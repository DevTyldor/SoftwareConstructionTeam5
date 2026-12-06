from sqlmodel import Field, SQLModel


# één rij per applicatie die de API mag gebruiken
class User(SQLModel, table=True):
    __tablename__ = "users"

    app: str = Field(primary_key=True)
    api_key: str = Field(unique=True)  # sla hier de SHA-256 hash op, niet de sleutel zelf


# rechten per applicatie en per resource (bv. "orders", "inventories")
class UserPermission(SQLModel, table=True):
    __tablename__ = "user_permissions"

    app: str = Field(foreign_key="users.app", primary_key=True)
    resource: str = Field(primary_key=True)
    position: int  # volgorde van de resource, zoals in user.json
    can_get: bool
    can_post: bool
    can_put: bool
    can_delete: bool

    # Permission Positions
    # 1 = Warehouses
    # 2 = Locations
    # 3 = Transfers
    # 4 = Items
    # 5 = Item lines
    # 6 = Item groups
    # 7 = Item types
    # 8 = Suppliers
    # 9 = Orders
    # 10 = Clients
    # 11 = Shipments
    # 12 = Inventories