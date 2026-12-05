def row_to_json(row):
    record = dict(row)

    if "row_no" in record:
        del record["row_no"]

    if "id_text" in record:
        if record["id_text"] is not None:
            record["id"] = record["id_text"]
        del record["id_text"]

    if "unit_weight_text" in record:
        if record["unit_weight_text"] is not None:
            record["unit_weight"] = record["unit_weight_text"]
        del record["unit_weight_text"]

    result = {}
    for column in record:
        if record[column] is not None or column == "shipping_notes":
            result[column] = record[column]

    return result


def rows_to_json(rows):
    records = []

    for row in rows:
        records.append(row_to_json(row))

    return records
