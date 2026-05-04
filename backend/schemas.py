from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class CustomerBase(BaseModel):
    phone_number: str
    name: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class MessageBase(BaseModel):
    message: str
    is_from_customer: bool = True

class MessageCreate(MessageBase):
    customer_id: int

class MessageResponse(MessageBase):
    id: int
    customer_id: int
    intent: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class LeadBase(BaseModel):
    intent: str
    amount: Optional[float] = None
    risk_level: str = "medium"

class LeadCreate(LeadBase):
    customer_id: int

class LeadUpdate(BaseModel):
    score: Optional[float] = None
    status: Optional[str] = None
    recommended_product: Optional[str] = None
    notes: Optional[str] = None

class LeadResponse(LeadBase):
    id: int
    customer_id: int
    score: float
    status: str
    recommended_product: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    message: str
    phone_number: str
    customer_name: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    lead_created: bool
    lead_score: Optional[float] = None
    recommendation: Optional[str] = None

class ProductBase(BaseModel):
    name: str
    category: str
    description: str
    min_amount: float
    max_amount: float
    interest_rate: float
    requirements: str

class ProductResponse(ProductBase):
    id: int

    class Config:
        from_attributes = True