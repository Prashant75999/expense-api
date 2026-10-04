from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel


class  ExpenseCreate(BaseModel):
    title : str
    amount : Decimal

class ExpenseOut(BaseModel):
    id : int
    title: str
    amount: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}

    