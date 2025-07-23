def my_shopping_cart_scheme(data) -> dict:
    return {
        "id": str(data["_id"]),
        "username": data["username"],
        "user_id": str(data["user_id"]),
        "product_name": data["product_name"],
        "product_id": str(data["product_id"]),
        "product_price": data["product_price"],
        "quantity": data["quantity"],
        "product_added_to_cart": data["product_added_to_cart"]
    }

def my_shopping_cart_schemes(products_list) -> list:
    return [my_shopping_cart_scheme(product) for product in products_list]