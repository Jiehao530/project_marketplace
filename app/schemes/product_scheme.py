def product_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "name": data["name"],
        "description": data["description"],
        "price": data["price"],
        "quantity": data["quantity"],
        "category": data["category"],
        "supplier": data["supplier"],
        "supplier_id": str(data["supplier_id"]),
        "upload_date": data["upload_date"],
    }