import os
import sys
sys.path.insert(os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status
from helpers.profiles_helper import existing_profile


router = APIRouter()

@router.get("/profile/{username}")
async def get_profile(username: str):
    search = await existing_profile(username)
    return search