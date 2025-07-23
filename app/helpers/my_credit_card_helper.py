import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import my_credit_card_collection
from models.my_credit_card import CreditCard
from schemes.my_credit_card_scheme import my_credit_card_scheme
from fastapi import HTTPException, status, Depends
import random

async def search_credit_cards(field: str, value):
    search = await my_credit_card_collection.find_one({field: value})
    if search:
        return CreditCard(**my_credit_card_scheme(search))
    else: 
        return None

async def generate_serial_number():
    while True:
        serial_number = random.randint(1111111111111111, 9999999999999999)
        search_result = await search_credit_cards("serial_number", serial_number)
        if not search_result:
            return serial_number
            
async def generate_pin():
    pin = random.randint(0000,9999)
    return pin