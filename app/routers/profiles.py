import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends
from helpers.profiles_helper import existing_profile
from helpers.users_helper import verify_token, existing_user, comparation_id
from models.user_model import UserFinal
from services.database import profile_collection, notification_collection
from bson import ObjectId
from helpers.notifications_helper import follower_notification
from schemes.notification_scheme import notifications_scheme

router = APIRouter()

@router.get("/profile/{username}", status_code=status.HTTP_202_ACCEPTED)
async def get_profile(username: str):
    search = await existing_profile(username)
    return search

@router.post("/profile/{username}/follow/{follow_profile}", status_code=status.HTTP_202_ACCEPTED)
async def follow_user(username: str, follow_profile: str, user: UserFinal = Depends(verify_token)):
    await existing_profile(username)
    user_link = await existing_user(username)
    await comparation_id(user_link.id, user.id)
    await existing_profile(follow_profile)
    user_follow = await existing_user(follow_profile)

    following = await profile_collection.update_one({"user_id": ObjectId(user.id)}, {"$addToSet": {"following": follow_profile}})
    if following.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This user couldn't be followed")
    
    follower = await profile_collection.update_one({"user_id": ObjectId(user_follow.id)}, {"$addToSet": {"followers": username}})
    if follower.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This user couldn't be followed")
    
    await follower_notification(follow_profile, user_follow.id, username)

    return {"detail": f"You are already following {follow_profile}"}

@router.get("/profile/{username}/notifications", status_code=status.HTTP_202_ACCEPTED)
async def get_notifications(username: str, user: UserFinal = Depends(verify_token)):
    user_link = await existing_user(username)
    await comparation_id(user_link.id, user.id)
    
    notifications_list = await notification_collection.find({"user_id": ObjectId(user.id)}).to_list()
    if not notifications_list:
        return {"message": "You don't have any notifications"}
    
    return notifications_scheme(notifications_list)