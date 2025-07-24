import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import my_debit_card_collection
from models.my_debit_card import DebitCard
from schemes.my_debit_card_scheme import my_debit_card_scheme
import random
from bson import ObjectId
from fastapi import HTTPException, status

async def search_debit_cards(field: str, value):
    search = await my_debit_card_collection.find_one({field: value})
    if search:
        return DebitCard(**my_debit_card_scheme(search))
    else: 
        return None

async def generate_serial_number():
    while True:
        serial_number = random.randint(1111111111111111, 9999999999999999)
        search_result = await search_debit_cards("serial_number", serial_number)
        if not search_result:
            return serial_number
            
async def generate_pin():
    pin = random.randint(0000,9999)
    return pin

async def existing_debit_card(holder_id):
    debit_card = await search_debit_cards("holder_id", ObjectId(holder_id))
    if debit_card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The debit card has not been found")
    return debit_card