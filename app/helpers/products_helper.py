import os
import sys
sys.path.insert(os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import product_collection
from schemes.product_scheme import product_scheme
from models.product_model import ProductFinal

async def search_products(field: str, value):
    search = await product_collection.find_one({field: value})
    if search:
        return ProductFinal(**product_scheme(search))
    else: 
        return None