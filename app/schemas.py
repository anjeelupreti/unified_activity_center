from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CustomerSchema(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True  


class ActivitySchema(BaseModel):
    id: int
    customer_id: int
    type: str
    title: str
    content: Optional[str]
    source: str
    created_at: Optional[datetime]

    class Config:
        from_attributes = True