import re
from datetime import datetime


from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel
from app.models.shipment_items import ShipmentItemIn


class ShipmentBase(SQLModel):
    id: int = Field(primary_key=True, gt=0)
    reference: str = Field(max_length=255)
    order_id: int = Field(gt=0)
    shipment_date: str = Field(max_length=255)
    shipment_type: str = Field(max_length=255)
    shipment_status: str = Field(max_length=255)
    carrier_name: str = Field(max_length=255)
    shipping_method: str = Field(max_length=255)
    payment_type: str = Field(max_length=255)


# Tabel in de database
class Shipment(ShipmentBase, table=True):
    __tablename__ = "shipments"

    created_at: str | None = None
    updated_at: str


# Body van POST en PUT
class ShipmentIn(ShipmentBase):
    model_config = ConfigDict(extra="forbid", strict=True)

    created_at: str | None = None
    updated_at: str | None = None
    items: list[ShipmentItemIn] | None = None

    @field_validator("*")
    def check_not_empty(cls, value):
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("mag niet leeg zijn")
        return value

    # referentie: "SHP-" gevolgd door precies 6 cijfers (bv. SHP-000001)
    @field_validator("reference")
    def check_reference(cls, value):
        if not re.fullmatch(r"SHP-\d{6}", value):
            raise ValueError("ongeldige shipmentreferentie")
        return value

    # vervoerder: alleen letters (ook met accenten) en spaties (bv. DHL Parcel)
    @field_validator("carrier_name")
    def check_carrier_name(cls, value):
        if not re.fullmatch(r"[A-Za-zÀ-ÿ\s]+", value):
            raise ValueError("ongeldige naam van vervoerder")
        return value

    # type: moet exact Incoming of Outgoing zijn
    @field_validator("shipment_type")
    def check_shipment_type(cls, value):
        if value not in ["Incoming", "Outgoing"]:
            raise ValueError("moet Incoming of Outgoing zijn")
        return value

    # status: moet exact Scheduled, Transit of Delivered zijn
    @field_validator("shipment_status")
    def check_shipment_status(cls, value):
        if value not in ["Scheduled", "Transit", "Delivered"]:
            raise ValueError("moet Scheduled, Transit of Delivered zijn")
        return value

    # verzendmethode: moet exact Standard, Express, Freight of Overnight zijn
    @field_validator("shipping_method")
    def check_shipping_method(cls, value):
        if value not in ["Standard", "Express", "Freight", "Overnight"]:
            raise ValueError("moet Standard, Express, Freight of Overnight zijn")
        return value

    # betaaltype: moet exact Automated of Manual zijn
    @field_validator("payment_type")
    def check_payment_type(cls, value):
        if value not in ["Automated", "Manual"]:
            raise ValueError("moet Automated of Manual zijn")
        return value

    # datum: geldige ISO 8601-tijd (bv. 2025-03-05T18:51:53Z)
    # created_at en updated_at mogen leeg zijn
    # "Z" wordt vervangen door "+00:00" omdat fromisoformat dat verwacht
    @field_validator("shipment_date", "created_at", "updated_at")
    def check_date(cls, value):
        if value is not None:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
