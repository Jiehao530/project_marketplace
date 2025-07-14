from pydantic import BaseModel, EmailStr
from datetime import datetime

class UserInput(BaseModel):
    username: str
    password: str
    email: EmailStr

class UserFinal(UserInput):
    id: str
    created_date: datetime
    last_login: datetime