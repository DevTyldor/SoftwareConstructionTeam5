from fastapi import Depends, FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.database import get_connection
from app.endpoints import audit
from app.endpoints import clients
from app.endpoints import inventories
from app.endpoints import item_groups
from app.endpoints import item_lines
from app.endpoints import item_types
from app.endpoints import items
from app.endpoints import locations
from app.endpoints import orders
from app.endpoints import reports
from app.endpoints import shipments
from app.endpoints import suppliers
from app.endpoints import transfers
from app.endpoints import warehouses

app = FastAPI(title="CargoHub")

app.include_router(warehouses.router)
app.include_router(locations.router)
app.include_router(transfers.router)
app.include_router(items.router)
app.include_router(item_lines.router)
app.include_router(item_groups.router)
app.include_router(item_types.router)
app.include_router(inventories.router)
app.include_router(suppliers.router)
app.include_router(orders.router)
app.include_router(clients.router)
app.include_router(shipments.router)
app.include_router(reports.router)
app.include_router(audit.router)


# FastAPI geeft standaard 422 maar onze API geeft 400
@app.exception_handler(RequestValidationError)
def validation_error(request: Request, error: RequestValidationError):
    content = jsonable_encoder({"detail": error.errors()})
    return JSONResponse(status_code=400, content=content)

# Voor de pipeline, dan weet ie of een request klaar is en door kan
@app.get("/api/v1/health")
def health(connection=Depends(get_connection)):
    connection.execute("SELECT 1")
    return {"status": "ok"}
