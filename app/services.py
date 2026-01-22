from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models import Product, Order
from app.schemas import OrderCreate

def process_create_order(db: Session, order_data: OrderCreate):
    """
    业务逻辑：处理订单创建、扣减库存
    """
    # 1. 获取商品
    product = db.query(Product).filter(Product.id == order_data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # 2. 校验库存数量必须为正
    if order_data.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be a positive integer")

    # 3. 校验库存是否充足
    if product.stock < order_data.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    # 4. 扣减库存 & 计算金额
    product.stock = product.stock - order_data.quantity
    total_price = product.price * order_data.quantity

    # 4. 创建订单记录
    new_order = Order(
        product_id=order_data.product_id,
        quantity=order_data.quantity,
        total_amount=total_price
    )
    
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    return new_order