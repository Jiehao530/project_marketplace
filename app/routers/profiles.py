from fastapi import APIRouter, HTTPException, status


router = APIRouter()

@router.get("/profile/{username}")
async def get_profile():