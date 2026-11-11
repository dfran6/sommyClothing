from typing import List
import uuid
from src.db.main import get_session
from fastapi import HTTPException, status, APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from .service import ProductService
from src.products.schemas import Product, ProductCreateModel, ProductUpdateModel
from src.auth_admin.dependencies import AccessTokenBearer, RoleChecker


product_router = APIRouter()
product_service = ProductService()
access_token_bearer = AccessTokenBearer()
role_checker = RoleChecker(['Admin','user'])



@product_router.get("/", response_model=List[Product])
async def get_all_products(session: AsyncSession = Depends(get_session), token_details : dict = Depends(access_token_bearer),_:bool = Depends(role_checker)) -> dict:
    products = await product_service.get_all_products(session)
    return products
    
@product_router.get("/user/{user_uid}", response_model=List[Product])
async def get_user_products_upload(user_uid: str, session: AsyncSession = Depends(get_session), token_details : dict = Depends(access_token_bearer),_:bool = Depends(role_checker)) -> dict:
    products = await product_service.get_user_products(user_uid, session)
    return products
    
@product_router.get('/{product_uid}', response_model=Product)
async def get_a_product(product_uid:str, session: AsyncSession = Depends(get_session), token_details : dict = Depends(access_token_bearer),_:bool = Depends(role_checker)):
    product = await product_service.get_product(product_uid,session)
    
    if product is not None:
        return product
    else:
       raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    
@product_router.post("/", status_code=status.HTTP_201_CREATED, response_model=Product)
async def create_a_product(product_data: ProductCreateModel, session: AsyncSession = Depends(get_session),token_details : dict = Depends(access_token_bearer),_:bool = Depends(role_checker)):
    user_id = token_details.get('user')['user_uid']
    
    new_product = await product_service.create_product(product_data,user_id, session)
    
    return new_product

@product_router.put("/{product_uid}", response_model= Product)
async def update_product(product_data:ProductUpdateModel, product_uid:str,session: AsyncSession = Depends(get_session), token_details : dict = Depends(access_token_bearer),_:bool = Depends(role_checker)):
    updated_product = await product_service.update_product(product_uid,product_data, session)
    
    if updated_product:
        return updated_product
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        
        

@product_router.delete('/{product_uid}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_uid:str, session: AsyncSession = Depends(get_session), token_details : dict = Depends(access_token_bearer),_:bool = Depends(role_checker)):
    product_to_delete = await product_service.delete_product(product_uid, session)
    
    if product_to_delete is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    else:
        return None
       