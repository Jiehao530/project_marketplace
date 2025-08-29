import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends, Form
from helpers.users_helper import verify_token, existing_user, comparation_id
from models.user_model import UserFinal
from services.database import my_shopping_cart_collection, product_collection, my_debit_card_collection
from schemes.my_shopping_cart_scheme import my_shopping_cart_schemes
from helpers.my_shopping_cart_helper import search_products_cart, get_total_price_of_products
from bson import ObjectId
from helpers.my_debit_card_helper import search_debit_cards

router = APIRouter()

@router.get("/user/{username}/my-shopping-cart", status_code=status.HTTP_202_ACCEPTED)
async def get_my_shopping_cart(username: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    products_list = await my_shopping_cart_collection.find({"user_id": ObjectId(user.id)}).to_list()
    if not products_list:
        return {"detail": "Your shopping cart is empty"}
    return my_shopping_cart_schemes(products_list)

@router.delete("/user/{username}/my-shopping-cart/{delete_product}", status_code=status.HTTP_200_OK)
async def delete_product_from_shopping_cart(username: str, delete_product: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    search = await search_products_cart("product_name", delete_product)
    if search is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The product was not found in your shopping cart")
    
    delete = await my_shopping_cart_collection.delete_one({"user_id": ObjectId(user.id), "_id": ObjectId(search.id)})
    if delete.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The product could not be removed from your shopping cart")
    
    return {"detail": f"The product {delete_product} has been successfully removed from your shopping cart"}

@router.get("/user/{username}/my-shopping-cart/total-price", status_code=status.HTTP_202_ACCEPTED)
async def get_total_price(username: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    total = await get_total_price_of_products(user.id)
    return {"total price": total}

@router.post("/user/{username}/my-shopping-cart/buy", status_code=status.HTTP_202_ACCEPTED)
async def buy_products(username: str, serial_number_debit_card: int = Form(...), pin_debit_card: int = Form(...), user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    search_debit_card = await search_debit_cards("serial_number", serial_number_debit_card)
    if search_debit_card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The debit card has not been found")
    if search_debit_card.pin != pin_debit_card:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The pin is incorrect")

    total_price = await get_total_price_of_products(user.id)
    if search_debit_card.balance < total_price:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You don't have enough money on your debit card to purchase the products")
    
    total_price_shopping_cart = 0
    product_not_purchased = []

    products_list = await my_shopping_cart_collection.find({"user_id": ObjectId(user.id)}).to_list()
    while True:
        for product in products_list:
            product_name = product["product_name"]
            product_id = product["product_id"]
            quantity = product["quantity"]
            price = product["product_price"]

            product = await product_collection.find_one({"_id": ObjectId(product_id), "name": product_name})
            
            if product is None:
                product_not_purchased.append(product_name)
                continue

            if product["quantity"] == 0:
                product_not_purchased.append(product_name)
                continue
            elif product["quantity"] < quantity:
                product_not_purchased.append(product_name)
                continue

            update = product["quantity"] - quantity
            quantity_update = await product_collection.update_one({"_id": ObjectId(product_id)}, {"$set": {"quantity": update}})
            if quantity_update.modified_count == 0:
                product_not_purchased.append(product_name)
            
            product_price = price * quantity
            total_price_shopping_cart += product_price
        break

    balance_update = search_debit_card.balance - total_price_shopping_cart

    if product_not_purchased:
        update_debit_card = await my_debit_card_collection.update_one({"_id": ObjectId(search_debit_card.id), "holder_id": ObjectId(user.id)}, {"$set": {"balance": balance_update}})
        if update_debit_card.modified_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error when purchasing the products")

        update_shopping_card = await my_shopping_cart_collection.delete_many({"username": username, "user_id": ObjectId(user.id)})
        if update_shopping_card.deleted_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error deleting products from the shopping cart")

        return {"detail": "Some products could not be purchased", "product not purchased": product_not_purchased}
    
    if total_price_shopping_cart == total_price:
        update_debit_card = await my_debit_card_collection.update_one({"_id": ObjectId(search_debit_card.id), "holder_id": ObjectId(user.id)}, {"$set": {"balance": balance_update}})
        if update_debit_card.modified_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error when purchasing the products")
        
        update_shopping_card = await my_shopping_cart_collection.delete_many({"username": username, "user_id": ObjectId(user.id)})
        if update_shopping_card.deleted_count == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error deleting products from the shopping cart")
            
        
        return {"detail": "All products in the shopping cart have been purchased successfully"}
