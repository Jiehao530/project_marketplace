import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from services.database import product_collection
from schemes.product_scheme import product_scheme
from models.product_model import ProductFinal
from fastapi import HTTPException, status

async def search_products(field: str, value):
    search = await product_collection.find_one({field: value})
    if search:
        return ProductFinal(**product_scheme(search))
    else: 
        return None

async def existing_product(name: str):
    search = await search_products("name", name)
    if search is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The product was not found")
    return search