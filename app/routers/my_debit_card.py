import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends
from helpers.users_helper import verify_token, existing_user, comparation_id
from models.user_model import UserFinal
from helpers.my_debit_card_helper import generate_serial_number, generate_pin, search_debit_cards
from bson import ObjectId
from datetime import datetime
from services.database import my_debit_card_collection
from schemes.my_debit_card_scheme import my_debit_card_scheme
from models.my_debit_card import DebitCard

router = APIRouter()

@router.post("/user/{username}/my-debit-card", status_code=status.HTTP_201_CREATED)
async def add_debit_card(username: str, user: UserFinal = Depends(verify_token)):
    search_user = await existing_user(username)
    await comparation_id(search_user.id, user.id)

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

    debit_card = search_debit_cards("holder_id", ObjectId(user.id))
    if debit_card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The debit card has not been found")
    return debit_card

