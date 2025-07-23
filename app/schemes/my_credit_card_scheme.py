def my_credit_card_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "holder": data["holder"],
        "holder_id": str(data["holder_id"]),
        "serial_number": data["serial_number"],
        "pin": data["pin"],
        "balance" : data["balance"],
        "created_date": data["created_date"]
    }