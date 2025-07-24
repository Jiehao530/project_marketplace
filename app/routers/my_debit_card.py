import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends, Form
from helpers.users_helper import verify_token, existing_user, comparation_id
from models.user_model import UserFinal
from helpers.my_debit_card_helper import generate_serial_number, generate_pin, search_debit_cards, existing_debit_card
from bson import ObjectId
from datetime import datetime
from services.database import my_debit_card_collection
from schemes.my_debit_card_scheme import my_debit_card_scheme, my_debit_card_scheme_visual
from models.my_debit_card import DebitCard

router = APIRouter()

@router.post("/user/{username}/my-debit-card", status_code=status.HTTP_201_CREATED)
async def add_debit_card(username: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    search_debit_card = await search_debit_cards("holder_id", ObjectId(user.id))
    if isinstance(search_debit_card, DebitCard):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You already have a debit card")

    serial_number = await generate_serial_number()
    pin = await generate_pin()

    data_debit_card = {
        "holder": user.username,
        "holder_id": ObjectId(user.id),
        "serial_number": serial_number,
        "pin": pin,
        "balance" : 0.0,
        "created_date": datetime.utcnow()
    }

    debit_card = await my_debit_card_collection.insert_one(data_debit_card)
    id = debit_card.inserted_id

    my_debit_card = await my_debit_card_collection.find_one({"_id", ObjectId(id), "holder_id", ObjectId(user.id)})
    if my_debit_card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The debit card has not been found")
    
    return DebitCard(**my_debit_card_scheme(my_debit_card))

@router.get("/user/{username}/my-debit-card", status_code=status.HTTP_202_ACCEPTED)
async def get_my_debit_card(username: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    debit_card = await existing_debit_card(user.id)
    return my_debit_card_scheme_visual(dict(debit_card))

@router.patch("/user/{username}/my-debit-card", status_code=status.HTTP_202_ACCEPTED)
async def add_funds_to_my_debit_card(username: str, funds: float = Form(...), user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

    debit_card = await existing_debit_card(user.id)

    add_funds = debit_card.balance + funds

    update_balance = await my_debit_card_collection.update_one({"holder_id": ObjectId(user.id), "_id": ObjectId(debit_card.id)}, {"$set": {"balance": add_funds}})
    if update_balance.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error adding funds to your debit card")
    
    return {"detail": f"The funds have been successfully added to your debit card"}
    