from fastapi import FastAPI

from app.orders.routes import router as orders_router

app = FastAPI(title="Kedai Orders API")
app.include_router(orders_router)
