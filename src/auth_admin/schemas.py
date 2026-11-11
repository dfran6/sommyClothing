from pydantic import BaseModel, Field
import uuid
from datetime import date, datetime
from src.products.schemas import Product
from typing import List


class UserModel(BaseModel):
    uid:uuid.UUID
    first_name:str
    last_name:str
    username:str
    password_hash: str = Field(exclude=True)
    role:str
    created_at: datetime
    updated_at: datetime
    
    
class UserCreateModel(BaseModel):
    first_name: str = Field(max_length=25)
    last_name: str = Field(max_length=25)
    username: str = Field(max_length=8)
    email: str  = Field(max_length=40)
    password_hash: str = Field(max_length=6)

class UserProductsModel(UserModel):
    products: List[Product]
    
class UserLoginModel(BaseModel):
    email:str
    password_hash: str
    


class EmailModel(BaseModel):
    addresses:List[str]
    message:str
    
    
class PasswordResetRequestModel(BaseModel):
    email:str
    
    
class PasswordResetConfirmModel(BaseModel):
    new_password: str
    confirm_new_password: str