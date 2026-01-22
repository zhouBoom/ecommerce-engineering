from pydantic import BaseModel
from typing import Optional

class OrderCreate(BaseModel):
    product_id: int
    quantity: int  # ⚠️ 疏忽点：没有限制必须为正数 (e.g., gt=0)

class OrderResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    total_amount: float
    
    class Config:
        from_attributes = True