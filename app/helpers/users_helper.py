import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import user_collection, token_collection
from schemes.user_scheme import user_scheme
from models.user_model import UserFinal
from jose import jwt, JWTError
from datetime import datetime, timedelta
from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

oauth2 = OAuth2PasswordBearer(tokenUrl="/login")

ACCESS_TOKEN_DURATION = timedelta(hours=10)
SECRET = "e3f1a8b7c9d6e4f2a1b0c3d5e7f8a9b6c4d2e0f1a3b5c7d9e6f4a2b0c1d3e5f7"
ALGORITHM = "HS256"

async def search_users(field: str, value):
    search = await user_collection.find_one({field: value})
    if search:
        return UserFinal(**user_scheme(search))
    else:
        return None

async def get_token(data_user: UserFinal):
    data_token = {
        "sub": data_user.username,
        "exp": datetime.utcnow() + ACCESS_TOKEN_DURATION
    }

    token = jwt.encode(data_token, SECRET, algorithm=ALGORITHM)

    await token_collection.insert_one({
        "user_id": ObjectId(data_user.id),
        "username": data_user.username,
        "token": token,
        "created_at": datetime.utcnow()
    })

    return token

async def existing_token(user_data: UserFinal):
    search_token = await token_collection.find_one_and_delete({"user_id": ObjectId(user_data.id)})
    if not search_token:
        pass

async def verify_token(token: str = Depends(oauth2)):
    try:
        data_token = jwt.decode(token, SECRET, algorithms=ALGORITHM, options={"verify_exp": False})

        expire = data_token.get("exp")
        if not expire:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is incorrect")
        if datetime.utcfromtimestamp(expire) < datetime.utcnow():
            await token_collection.delete_one({"token": token})
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is expire")
        
        username = data_token.get("sub")
        if not username:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is incorrect")
        user = await search_users("username", username)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is incorrect")
        return user

    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="The token is incorrect")

async def existing_user(username: str):
    user = await search_users("username", username)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The username not found")
    return user

async def comparation_id(username_id, user_id):
    if username_id != user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You don't have permission to access this user")