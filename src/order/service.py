from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from src.db.models import Order, OrderItem, Product
from src.order.schema import OrderResponse, OrderListResponse, OrderItemCreate
import uuid
from datetime import datetime
from sqlalchemy.exc import IntegrityError
import logging

logger = logging.getLogger(__name__)


class OrderService:
    """Service for managing orders - receives data from Paystack webhook"""
    
    @staticmethod
    async def create_order_from_paystack(
        session: AsyncSession,
        paystack_reference: str,
        customer_email: str,
        items: list[OrderItemCreate],
        total_price: float
    ) -> OrderResponse:
        """Create order from Paystack webhook data"""
        try:
            # Validate all products exist and are available
            for item in items:
                product = await session.get(Product, item.product_uid)
                if not product:
                    raise ValueError(f"Product {item.product_uid} not found")
                
                if not product.is_avaliable:
                    raise ValueError(f"Product {product.name} is not available")
            
            # Create order with Paystack reference
            order = Order(
                uid=uuid.uuid4(),
                paystack_reference=paystack_reference,
                customer_email=customer_email,
                total_price=total_price,
                status="completed",  # Already paid via Paystack
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            session.add(order)
            await session.flush()
            
            # Create order items
            for item in items:
                product = await session.get(Product, item.product_uid)
                order_item = OrderItem(
                    uid=uuid.uuid4(),
                    order_uid=order.uid,
                    product_uid=item.product_uid,
                    quantity=item.quantity,
                    price_at_purchase=product.price * item.quantity,
                    created_at=datetime.now()
                )
                session.add(order_item)
            
            await session.commit()
            await session.refresh(order)
            
            logger.info(f"Order {order.uid} created from Paystack payment {paystack_reference}")
            return OrderResponse.model_validate(order)
            
        except ValueError as e:
            await session.rollback()
            logger.error(f"Validation error: {str(e)}")
            raise
        except IntegrityError as e:
            await session.rollback()
            logger.error(f"Database integrity error: {str(e)}")
            raise ValueError("Order already exists for this Paystack reference")
        except Exception as e:
            await session.rollback()
            logger.error(f"Error creating order: {str(e)}")
            raise
    
    
    @staticmethod
    async def get_order(session: AsyncSession, order_uid: uuid.UUID) -> OrderResponse:
        """Get a single order by uid"""
        try:
            order = await session.get(Order, order_uid)
            
            if not order:
                raise ValueError(f"Order {order_uid} not found")
            
            return OrderResponse.model_validate(order)
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error fetching order: {str(e)}")
            raise
    
    @staticmethod
    async def get_all_orders(session: AsyncSession, skip: int = 0, limit: int = 10) -> list[OrderListResponse]:
        """Get all orders with pagination"""
        try:
            statement = select(Order).offset(skip).limit(limit).order_by(Order.created_at.desc())
            result = await session.exec(statement)
            orders = result.all() 
            
            return [OrderListResponse.model_validate(order) for order in orders]
        except Exception as e:
            logger.error(f"Error fetching orders: {str(e)}")
            raise
    
    
    @staticmethod
    async def delete_order(session: AsyncSession, order_uid: uuid.UUID) -> dict:
        """Delete an order and its items"""
        try:
            order = await session.get(Order, order_uid)
            if not order:
                raise ValueError(f"Order {order_uid} not found")
            
            # Delete order items first
            statement = select(OrderItem).where(OrderItem.order_uid == order_uid)
            result = await session.exec(statement)
            items =  result.all()
            
            for item in items:
                await session.delete(item)
            
            # Delete order
            await session.delete(order)
            await session.commit()
            
            logger.info(f"Order {order_uid} deleted successfully")
            return {"message": f"Order {order_uid} deleted successfully"}
            
        except ValueError:
            raise
        except Exception as e:
            await session.rollback()
            logger.error(f"Error deleting order: {str(e)}")
            raise
    
    
    @staticmethod
    async def get_orders_by_email(session: AsyncSession, email: str, skip: int = 0, limit: int = 10) -> list[OrderListResponse]:
        """Get orders by customer email"""
        try:
            statement = select(Order).where(
                Order.customer_email == email
            ).offset(skip).limit(limit).order_by(Order.created_at.desc())
            
            result = await session.exec(statement)
            orders = result.all() 
            
            return [OrderListResponse.model_validate(order) for order in orders]
        except Exception as e:
            logger.error(f"Error fetching orders by email: {str(e)}")
            raise
