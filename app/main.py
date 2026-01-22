from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models import Product
from app.schemas import OrderCreate, OrderResponse
from app.services import process_create_order

# 自动创建表结构
Base.metadata.create_all(bind=engine)

app = FastAPI(title="E-commerce Core Service")

@app.on_event("startup")
def seed_data():
    """初始化测试数据：iPhone 15"""
    db = next(get_db())
    if not db.query(Product).first():
        iphone = Product(name="iPhone 15", price=5999.0, stock=100)
        db.add(iphone)
        db.commit()

@app.post("/orders", response_model=OrderResponse)
def create_order_endpoint(order: OrderCreate, db: Session = Depends(get_db)):
    try:
        return process_create_order(db, order)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))