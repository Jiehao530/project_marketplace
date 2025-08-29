import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import profile_collection
from bson import ObjectId
from models.profile_model import UserProfile
from schemes.profile_scheme import profile_scheme
from fastapi import HTTPException, status

async def insert_profile(username: str, user_id):
    data_profile = {
        "user_id": ObjectId(user_id),
        "username": username,
        "following": [],
        "followers": []
    }
    await profile_collection.insert_one(data_profile)

async def search_profiles(field: str, value):
    search = await profile_collection.find_one({field: value})
    if search:
        return UserProfile(**profile_scheme(search))
    else: 
        return None

async def existing_profile(username: str):
    profile = await search_profiles("username", username)
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The username not found")
    return profile