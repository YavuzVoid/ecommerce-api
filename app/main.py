from fastapi import FastAPI
from app.database import engine, Base
from app.routes.auth import router as auth_router
from app.routes.category import router as category_router
from app.routes.product import router as product_router
from app.routes.cart import router as cart_router
from app.routes.order import router as order_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-Commerce API",
    description="Ürün, kategori, sepet ve sipariş yönetimi API'si",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(category_router)
app.include_router(product_router)
app.include_router(cart_router)
app.include_router(order_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
