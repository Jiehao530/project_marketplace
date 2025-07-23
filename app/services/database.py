from motor.motor_asyncio import AsyncIOMotorClient
import os 
from dotenv import load_dotenv

load_dotenv("../.env")

MONGO_CONNECTION = os.getenv("MONGO_URI")

client = AsyncIOMotorClient(MONGO_CONNECTION)["database"]
user_collection = client["users"]
token_collection = client["tokens"]
profile_collection = client["profiles"]
notification_collection = client["notifications"]
product_collection = client["products"]
my_shopping_cart_collection = client["my_shopping_cart"]
my_credit_card_collection = client["my_credit_card"]