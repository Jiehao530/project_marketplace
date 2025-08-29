def my_debit_card_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "holder": data["holder"],
        "holder_id": str(data["holder_id"]),
        "serial_number": data["serial_number"],
        "pin": data["pin"],
        "balance" : data["balance"],
        "created_date": data["created_date"]
    }

def my_debit_card_scheme_visual(data) -> dict:
    serial_number = str(data["serial_number"])
    number = serial_number[-3:]
    serial_number_censor = "*************" + number
    
    return {
        "id": data["id"],
        "holder": data["holder"],
        "holder_id": data["holder_id"],
        "serial_number": serial_number_censor,
        "pin": "****",
        "balance" : data["balance"],
        "created_date": data["created_date"]
    }