import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import notification_collection
from bson import ObjectId
from datetime import datetime
from fastapi import HTTPException, status

async def follower_notification(username: str, user_id, follower_user: str):
    data_notification = {
        "user_id": ObjectId(user_id),
        "username": username,
        "message": f"{follower_user} has followed you",
        "notification_date": datetime.utcnow()
    }
    notification = await notification_collection.insert_one(data_notification)
    if notification is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error sending notification")