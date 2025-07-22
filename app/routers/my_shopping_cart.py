import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends
from helpers.users_helper import verify_token, existing_user, comparation_id
from models.user_model import UserFinal
from services.database import my_shopping_cart_collection
from schemes.my_shopping_cart_scheme import my_shopping_cart_schemes

router = APIRouter()

@router.get("/user/{username}/my-shopping-cart", status_code=status.HTTP_202_ACCEPTED)
async def get_my_shopping_cart(username: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    products_list = await my_shopping_cart_collection.find({"user_id": user.id}).to_list
    if not products_list:
        return {"detail": "Your shopping cart is empty"}
    return my_shopping_cart_schemes(products_list)
