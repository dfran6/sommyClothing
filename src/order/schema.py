from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field
import uuid
from datetime import datetime


class OrderItemCreate(BaseModel):
    product_uid: uuid.UUID
    quantity: int = Field(gt=0)


class OrderItemResponse(BaseModel):
    uid: uuid.UUID
    product_uid: uuid.UUID
    quantity: int
    price_at_purchase: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class PaystackWebhookPayload(BaseModel):
    """Schema for Paystack webhook payload"""
    event: str
    data: dict


class OrderResponse(BaseModel):
    uid: uuid.UUID
    paystack_reference: str
    status: str
    total_price: float
    customer_email: str
    items: List[OrderItemResponse]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    uid: uuid.UUID
    paystack_reference: str
    status: str
    total_price: float
    customer_email: str
    created_at: datetime
    
    class Config:
        from_attributes = True