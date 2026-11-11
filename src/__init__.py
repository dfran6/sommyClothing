from fastapi import FastAPI
from fastapi.responses import JSONResponse
from src.db.main import init_db
from src.middleware import register_middleware
from src.products.routes import product_router
from src.auth_admin.routes import auth_router
from src.order.routes import order_router
from contextlib import asynccontextmanager

@asynccontextmanager
async def life_span(app:FastAPI):
    print(f"server is starting")
    await init_db()
    yield
    print(f"server has been stopped")


version ='v1'

app = FastAPI(
    title='Sommy-Clothing',
    description="A REST API for a clothing brand website",
    version= version,
)

register_middleware(app)


app.include_router(product_router, prefix=f"/api/{version}/products",tags=["Product"])
app.include_router(auth_router, prefix=f"/api/{version}/auth", tags=["Auth" ])
app.include_router(order_router, prefix=f"/api/{version}/order", tags=["Order" ])

