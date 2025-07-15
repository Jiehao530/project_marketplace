import os
import sys
sys.path.insert(os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import profile_collection
from bson import ObjectId

async def insert_profile(username: str, user_id):
    data_profile = {
        "user_id": ObjectId(user_id),
        "username": username,
        "following": [],
        "followers": []
    }
    await profile_collection.insert_one(data_profile)
