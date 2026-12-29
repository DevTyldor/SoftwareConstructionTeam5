def add_audit_row(connection, user, action, inventory, field, old_value):
    new_value = inventory[field]
    if new_value == old_value:
        return

    sql = """
        INSERT INTO inventory_audit (
            changed_at, app, action, item_id, location_id, field, old_value, new_value
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (
        inventory["updated_at"],
        user["app"],
        action,
        inventory["item_id"],
        inventory["location_id"],
        field,
        old_value,
        new_value,
    )
    connection.execute(sql, values)
