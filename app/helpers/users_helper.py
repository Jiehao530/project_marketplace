import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import user_collection
from schemes.user_scheme import user_scheme
from models.user_model import UserFinal

async def search_users(field: str, value):
    search = await user_collection.find_one({field: value})
    if search:
        return UserFinal(**user_scheme(search))
    else:
        return None