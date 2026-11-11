from typing import List
from fastapi import status, APIRouter, Depends, HTTPException, Query, Request
from sqlmodel.ext.asyncio.session import AsyncSession
import uuid
import logging
from src.order.schema import OrderResponse, OrderListResponse, OrderItemCreate
from src.order.service import OrderService
from src.db.main import get_session
from src.auth_admin.dependencies import get_current_user


logger = logging.getLogger(__name__)

order_router = APIRouter()


@order_router.post(
    "/webhook/paystack",
    status_code=status.HTTP_200_OK,
    summary="Paystack webhook endpoint"
)
async def handle_paystack_webhook(
    request: Request,
    session: AsyncSession = Depends(get_session)
):
    """
    Handle Paystack payment webhook.
    Called by Paystack after successful payment.
    """
    try:
        payload = await request.json()
        
        # TODO: Verify webhook signature with Paystack
        # This is important for security
        
        if payload.get('event') != 'charge.success':
            return {"status": "ignored"}
        
        data = payload.get('data', {})
        paystack_reference = data.get('reference')
        customer_email = data.get('customer', {}).get('email')
        amount = data.get('amount', 0) / 100  # Convert from cents
        
        if not paystack_reference or not customer_email:
            raise ValueError("Missing required fields from Paystack")
        
        # Extract items from Paystack metadata (you'll store this in Paystack)
        metadata = data.get('metadata', {})
        items_data = metadata.get('items', [])
        
        items = [
            OrderItemCreate(
                product_uid=uuid.UUID(item['product_uid']),
                quantity=item['quantity']
            )
            for item in items_data
        ]
        
        if not items:
            raise ValueError("No items found in Paystack metadata")
        
        # Create order from Paystack data
        order = await OrderService.create_order_from_paystack(
            session=session,
            paystack_reference=paystack_reference,
            customer_email=customer_email,
            items=items,
            total_price=amount
        )
        
        logger.info(f"Order created from Paystack: {order.uid}")
        return {"status": "success", "order_id": str(order.uid)}
        
    except ValueError as e:
        logger.error(f"Paystack webhook validation error: {str(e)}")
        return {"status": "error", "detail": str(e)}
    except Exception as e:
        logger.error(f"Paystack webhook error: {str(e)}")
        return {"status": "error", "detail": "Failed to process webhook"}


@order_router.get(
    "/",
    response_model=List[OrderListResponse],
    summary="Get all orders",
    dependencies=[Depends(get_current_user)]
)
async def get_all_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    session: AsyncSession = Depends(get_session)
):
    """
    Get all orders with pagination.
    
    - **skip**: Number of orders to skip
    - **limit**: Maximum number of orders to return (1-100)
    """
    try:
        orders = await OrderService.get_all_orders(session, skip=skip, limit=limit)
        return orders
    except Exception as e:
        logger.error(f"Error fetching orders: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch orders")


@order_router.get(
    "/email/{email}",
    response_model=List[OrderListResponse],
    summary="Get orders by customer email",
    dependencies=[Depends(get_current_user)]
)
async def get_orders_by_email(
    email: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    session: AsyncSession = Depends(get_session)
):
    """
    Get all orders for a specific customer email.
    
    - **email**: Customer email address
    - **skip**: Number of orders to skip
    - **limit**: Maximum number of orders to return
    """
    try:
        orders = await OrderService.get_orders_by_email(session, email=email, skip=skip, limit=limit)
        return orders
    except Exception as e:
        logger.error(f"Error fetching orders by email: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch orders")


@order_router.get(
    "/{order_uid}",
    response_model=OrderResponse,
    summary="Get a single order",
    dependencies=[Depends(get_current_user)]
)
async def get_order(
    order_uid: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    """
    Get a single order by ID.
    
    - **order_uid**: Order UUID
    """
    try:
        order = await OrderService.get_order(session, order_uid)
        return order
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Order {order_uid} not found")
    except Exception as e:
        logger.error(f"Error fetching order: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch order")


@order_router.delete(
    "/{order_uid}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an order",
    dependencies=[Depends(get_current_user)]
)
async def delete_order(
    order_uid: uuid.UUID,
    session: AsyncSession = Depends(get_session)
):
    """
    Delete an order and all its items.
    
    - **order_uid**: Order UUID
    """
    try:
        await OrderService.delete_order(session, order_uid)
        return None
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Order {order_uid} not found")
    except Exception as e:
        logger.error(f"Error deleting order: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete order")