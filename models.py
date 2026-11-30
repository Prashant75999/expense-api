from sqlalchemy import Numeric , String , func , text
from sqlalchemy.orm import Mapped , mapped_column
from datetime import datetime
from database import Base

class Expense(Base):
    __tablename__ = "expenses"

    id : Mapped[int]  = mapped_column(primary_key = True , index = True)
    title : Mapped[str] = mapped_column(String(100) , nullable = False)
    amount: Mapped[float] = mapped_column(Numeric(10,2) , nullable = False)
    category:Mapped[str]= mapped_column(String(50),nullable=False,default="Other",server_default=text("Other"))
    created_at : Mapped[datetime] = mapped_column(default = func.now())