from pydantic import BaseModel
from typing import List

class UserProfile(BaseModel):
    id: str
    user_id: str
    username: str
    following: List[str] = []
    followers: List[str] = []