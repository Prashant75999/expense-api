from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel


class  ExpenseCreate(BaseModel):
    title : str
    amount : Decimal
    category: str = "Other"

class ExpenseOut(BaseModel):
    id : int
    title: str
    amount: Decimal
    category: str
    created_at: datetime

    model_config = {"from_attributes": True}

    