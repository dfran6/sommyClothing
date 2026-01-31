from typing import List,Optional
from sqlmodel import Relationship, SQLModel, Field, Column
import sqlalchemy.dialects.postgresql as pg
import uuid
from datetime import datetime



class User(SQLModel, table=True):
    __tablename__ = 'users'
        
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable =False,
            primary_key=True,
            default = uuid.uuid4
        )
    )
    username: str = Field(sa_column=Column(pg.VARCHAR, unique=True, nullable=False))
    email: str = Field(sa_column=Column(pg.VARCHAR, unique=True, nullable=False, index=True))
    first_name: str
    last_name: str
    role : str = Field(sa_column=Column(
        pg.VARCHAR, nullable=False, server_default ="user"
    ))
    is_verified : bool = False
    password_hash: str = Field(exclude=True)
    created_at: datetime = Field(sa_column= Column(pg.TIMESTAMP, default=datetime.now))
    updated_at: datetime = Field(sa_column= Column(pg.TIMESTAMP, default=datetime.now))
    products: List["Product"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy":"selectin"})
    
    
    def __repr__(self):
        return f"<User {self.username}>"
    
    


class Product(SQLModel, table= True):
    __tablename__ = 'products'
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable =False,
            primary_key=True,
            default = uuid.uuid4
        )
    )
    name: str = Field(sa_column=Column(pg.VARCHAR, index=True))
    description: str
    price: float = Field(gt=0)
    category: str
    color: str
    image_url: str
    is_avaliable: bool = False
    user_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="users.uid")
    created_at: datetime = Field(sa_column= Column(pg.TIMESTAMP, default=datetime.now))
    updated_at: datetime = Field(sa_column= Column(pg.TIMESTAMP, default=datetime.now))
    user: Optional["User"] = Relationship(back_populates="products")
    order_items: List["OrderItem"] = Relationship(back_populates="product")

    def __repr__(self):
        return f"<Product {self.name}>"
    
    
# Order and OrderItem models
class OrderItem(SQLModel, table=True):
    __tablename__ = 'order_items'
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    order_uid: uuid.UUID = Field(foreign_key="order.uid")
    product_uid: uuid.UUID = Field(foreign_key="products.uid")
    quantity: int = Field(gt=0)
    price_at_purchase: float = Field(gt=0)
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    
    order: Optional["Order"] = Relationship(back_populates="items")
    product: "Product" = Relationship()

    def __repr__(self):
        return f"<OrderItem order_uid={self.order_uid} product_uid={self.product_uid}>"


class Order(SQLModel, table=True):
    __tablename__ = 'order'
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    paystack_reference: str = Field(sa_column=Column(pg.VARCHAR, unique=True, index=True))
    customer_email: str = Field(sa_column=Column(pg.VARCHAR))
    status: str = Field(sa_column=Column(pg.VARCHAR, server_default="completed"))
    total_price: float = Field(gt=0)
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    
    items: List["OrderItem"] = Relationship(back_populates="order", sa_relationship_kwargs={"lazy":"selectin"})

    def __repr__(self):
        return f"<Order uid={self.uid} paystack_ref={self.paystack_reference}>"