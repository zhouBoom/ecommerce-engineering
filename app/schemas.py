from pydantic import BaseModel, Field
from typing import Optional

class OrderCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0, description="Must be a positive integer")

class OrderResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    total_amount: float
    
    class Config:
        from_attributes = True