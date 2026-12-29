from fastapi import Depends, HTTPException, Request, Security
from fastapi.security import APIKeyHeader

from app.database import get_connection

api_key_header = APIKeyHeader(name="API_KEY", auto_error=False)


def get_user(connection, api_key):
    sql = "SELECT app FROM users WHERE api_key = %s"
    return connection.execute(sql, (api_key,)).fetchone()


def get_permission(connection, app, resource):
    sql = """
        SELECT can_get, can_post, can_put, can_delete
        FROM user_permissions
        WHERE app = %s AND resource = %s
    """
    return connection.execute(sql, (app, resource)).fetchone()


def is_allowed(permission, method):
    if method == "GET":
        return permission["can_get"]
    if method == "POST":
        return permission["can_post"]
    if method == "PUT":
        return permission["can_put"]
    if method == "DELETE":
        return permission["can_delete"]
    return False


def check_access(request: Request, api_key: str = Security(api_key_header), connection=Depends(get_connection)):
    if not api_key:
        raise HTTPException(status_code=401)

    user = get_user(connection, api_key)
    if user is None:
        raise HTTPException(status_code=401)

    # /api/v1/item_types/1 | is dan nu: item_types
    resource = request.url.path.split("/")[3]

    # /api/v2/reports/orders | rapport van orders (dus de rechten van orders)
    if resource == "reports":
        resource = request.url.path.split("/")[4]

    # /api/v2/audit/inventory | heeft dezelfde rechten als inventories
    if resource == "audit":
        resource = "inventories"

    permission = get_permission(connection, user["app"], resource)
    if permission is None:
        raise HTTPException(status_code=403, detail="Access denied to this resource.")

    if not is_allowed(permission, request.method):
        raise HTTPException(status_code=403, detail="Access denied to this resource.")

    return user
