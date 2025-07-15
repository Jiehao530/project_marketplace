import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends
from models.user_model import UserInput, UserFinal
from helpers.users_helper import search_users, get_token, existing_token, verify_token, existing_user, comparation_id
from services.database import user_collection
from datetime import datetime
from passlib.context import CryptContext
from bson import ObjectId
from schemes.user_scheme import user_scheme_visual
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from helpers.profiles_helper import insert_profile


router = APIRouter()
crypt = CryptContext(schemes=["bcrypt"])
oauth2 = OAuth2PasswordBearer(tokenUrl="/login")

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

    try:
        insert_profile(data.username, id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error creating user profile")

    search = await search_users("_id", ObjectId(id))
    return UserFinal(**user_scheme_visual(search))

@router.post("/login", status_code=status.HTTP_200_OK)
async def login_user(username_and_password: OAuth2PasswordRequestForm = Depends()):
    search = await search_users("username", username_and_password.username)
    if not search:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The username doesn't exist")
    if not crypt.verify(username_and_password.password, search.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The password is incorrect")

    await existing_token(search)
    try:
        await user_collection.update_one({"_id", ObjectId(search.id)}, {"$set": {"last_login": datetime.utcnow()}})
    except Exception:
        pass
    
    token = await get_token(search)
    return {"token": token, "token_type": "Bearer"}

@router.get("/user/{username}", status_code=status.HTTP_202_ACCEPTED)
async def get_user(username: str, user: UserFinal = Depends(verify_token)):
    search = await existing_user(username)
    await comparation_id(search.id, user.id)

    return user_scheme_visual(dict(user))

@router.patch("/user/{username}", status_code=status.HTTP_202_ACCEPTED)
async def update_user(username: str, new_user: UserInput, user: UserFinal = Depends(verify_token)):
    search = await existing_user(username)
    await comparation_id(search.id, user.id)

    new_email = await user_collection.find_one({"email": new_user.email, "_id": {"$ne": ObjectId(user.id)}})
    if new_email is not None:
        raise HTTPException(status_code=status.HTTP_302_FOUND, detail="This username has been used")
    new_username = await user_collection.find_one({"username": new_user.username, "_id": {"$ne": ObjectId(user.id)}})
    if new_username is not None:
        raise HTTPException(status_code=status.HTTP_302_FOUND, detail="This username has been used")
    
    new_user_dict = dict(new_user)
    if "password" in new_user_dict:
       new_user_dict["password"] = crypt.hash(new_user.password) 
    
    update = await user_collection.update_one({"_id": ObjectId(user.id)}, {"$set": new_user_dict})
    if update.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The user couldn't be updated")
    
    search_update_user = await search_users("_id", ObjectId(user.id))
    return user_scheme_visual(dict(search_update_user))

@router.delete("/user/{username}", status_code=status.HTTP_200_OK)
async def delete_user(username: str, user: UserFinal = Depends(verify_token)):
    search = await existing_user(username)
    await comparation_id(search.id, user.id)

    delete = await user_collection.delete_one({"_id": ObjectId(user.id)})
    if delete.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The user couldn't be deleted")
    return {"detail": f"User {username} has been successfully deleted"}
                  