from pydantic import BaseModel
import uuid
from datetime import  datetime


class Product(BaseModel):
    uid: uuid.UUID
    name:str
    description:str
    price: float
    category: str
    color: str
    image_url: str
    is_avaliable: bool = False
    user_uid: uuid.UUID  #added this to show the user that added the product
    created_at: datetime
    updated_at: datetime
    

class ProductCreateModel(BaseModel):
    name:str
    description:str
    price: float
    category: str
    color: str
    image_url: str
    is_avaliable: bool = False
    
class ProductUpdateModel(BaseModel):
    name:str
    description:str
    price: float
    category: str
    color: str
    image_url: str
    is_avaliable: bool = False
    
class ProductOrdered(BaseModel):
    uid: uuid.UUID
    name:str
    description:str
    price: float
    category: str
    color: str
    image_url: str