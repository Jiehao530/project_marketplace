import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../"))
from fastapi import APIRouter, HTTPException, status, Depends
from models.product_model import ProductInput, ProductFinal
from models.user_model import UserFinal
from helpers.users_helper import verify_token
from bson import ObjectId
from datetime import datetime
from services.database import product_collection
from helpers.products_helper import search_products
from schemes.product_scheme import product_scheme

router = APIRouter()

@router.post("/product/upload", status_code=status.HTTP_201_CREATED)
async def upload_product(data: ProductInput, user: UserFinal = Depends(verify_token)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You must log in to upload a product")
    
    data_dict = dict(data)
    data_dict["supplier"] = user.username
    data_dict["supplier_id"] = ObjectId(user.id)
    data_dict["upload_date"] = datetime.utcnow()

    new_product = await product_collection.insert_one(data_dict)
    id = new_product.inserted_id

    search = await search_products("_id", ObjectId(id))
    return ProductFinal(**product_scheme(search))

@router.get("/product/{name}", status_code=status.HTTP_202_ACCEPTED)
async def get_product(name: str):
    search = await search_products("name", name)
    if search is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="The product was not found")
    return search
