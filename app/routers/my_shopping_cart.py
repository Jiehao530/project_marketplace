import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends, Form
from helpers.users_helper import verify_token, existing_user, comparation_id
from models.user_model import UserFinal
from services.database import my_shopping_cart_collection
from schemes.my_shopping_cart_scheme import my_shopping_cart_schemes
from helpers.my_shopping_cart_helper import search_products_cart, get_total_price_of_products
from bson import ObjectId

router = APIRouter()

@router.get("/user/{username}/my-shopping-cart", status_code=status.HTTP_202_ACCEPTED)
async def get_my_shopping_cart(username: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    products_list = await my_shopping_cart_collection.find({"user_id": user.id}).to_list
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
    
    delete = await my_shopping_cart_collection.delete_one({"user_id": user.id, "_id": ObjectId(search.id)})
    if delete.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The product could not be removed from your shopping cart")
    
    return {"detail": f"The product {delete_product} has been successfully removed from your shopping cart"}

@router.post("/user/{username}/my-shopping-cart/total-price", status_code=status.HTTP_202_ACCEPTED)
async def get_total_price(username: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    await get_total_price_of_products(user.id)
