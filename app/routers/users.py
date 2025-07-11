import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status
from models.user_model import UserInput, UserFinal
from helpers.users_helper import search_users
from services.database import user_collection
from datetime import datetime
from passlib.context import CryptContext
from bson import ObjectId
from schemes.user_scheme import user_scheme_visual


router = APIRouter()
crypt = CryptContext(schemes=["bcrypt"])

@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup_user(data: UserInput):
    if await search_users("email", data.email):
        raise HTTPException(status_code=status.HTTP_302_FOUND, detail="This email has been used")
    if await search_users("username", data.username):
        raise HTTPException(status_code=status.HTTP_302_FOUND, detail="This username has been used")
    
    data_dict = dict(data)
    data_dict["password"] = crypt.hash(data.password)
    data_dict["created_date"] = datetime.utcnow()
    data_dict["last_login"] = datetime.utcnow()

    new_user = await user_collection.insert_one(data_dict)
    id = new_user.inserted_id

    search = search_users("_id", ObjectId(id))
    return UserFinal(**user_scheme_visual(search))
