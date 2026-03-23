from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.cart import CartItem
from app.models.product import Product
from app.models.user import User
from app.schemas.cart import CartItemAdd, CartResponse, CartItemResponse
from app.auth import get_current_user

router = APIRouter(prefix="/api/cart", tags=["cart"])


@router.get("/", response_model=CartResponse)
def get_cart(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart_items = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    items = []
    total = 0.0
    for item in cart_items:
        subtotal = item.product.price * item.quantity
        total += subtotal
        items.append(CartItemResponse(
            id=item.id, product_id=item.product_id,
            product_name=item.product.name, price=item.product.price,
            quantity=item.quantity, subtotal=subtotal,
        ))
    return CartResponse(items=items, total=round(total, 2))


@router.post("/", status_code=201)
def add_to_cart(data: CartItemAdd, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    product = db.query(Product).filter(Product.id == data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Ürün bulunamadı")
    if product.stock < data.quantity:
        raise HTTPException(status_code=400, detail="Yetersiz stok")

    # Sepette aynı ürün varsa miktarı güncelle
    existing = db.query(CartItem).filter(CartItem.user_id == user.id, CartItem.product_id == data.product_id).first()
    if existing:
        existing.quantity += data.quantity
    else:
        existing = CartItem(user_id=user.id, product_id=data.product_id, quantity=data.quantity)
        db.add(existing)
    db.commit()
    return {"message": "Ürün sepete eklendi"}


@router.delete("/{item_id}")
def remove_from_cart(item_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.user_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Sepet öğesi bulunamadı")
    db.delete(item)
    db.commit()
    return {"message": "Ürün sepetten çıkarıldı"}


@router.delete("/")
def clear_cart(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db.query(CartItem).filter(CartItem.user_id == user.id).delete()
    db.commit()
    return {"message": "Sepet temizlendi"}
