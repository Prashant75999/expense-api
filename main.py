from fastapi import FastAPI , Depends , HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session


from database import SessionLocal
from models import Expense
from schemas import ExpenseCreate, ExpenseOut

app = FastAPI()

def get_db():
    db =  SessionLocal()

    try: 
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message" : "Expense API is running!"}

@app.post("/expenses", response_model  = ExpenseOut)
def create_expense(data: ExpenseCreate , db: Session = Depends(get_db)):
    expense = Expense(title = data.title , amount = data.amount)
    db.add(expense)
    db.commit()
    db.refresh(expense)

    return expense

@app.get("/expenses"  , response_model = list[ExpenseOut])
def list_expenses(db: Session = Depends(get_db)):
    return db.scalars(select(Expense)).all()

@app.get("/expenses/{expense_id}" , response_model = ExpenseOut)
def get_expense(expense_id : int , db : Session = Depends(get_db)):
    expense = db.get(Expense , expense_id)
    if expense is None: 
        raise HTTPException(Status_code = 404 , detail = "Expense not found")
    return expense

@app.put("/expenses/{expense_id}" , response_model = ExpenseOut)
def update_expense(expense_id : int  , data: ExpenseCreate, db: Session= Depends(get_db)):
    expense = db.get(Expense, expense_id) 
    if expense is None : 
        raise HTTPException(status_code = 404 , detail = "Expense not found")
    expense.title = data.title
    expense.amount = data.amount
    db.commit()
    return expense


@app.delete("/expenses/{expense_id}" , status_code = 204)
def delete_expenses(expense_id : int , db: Session = Depends(get_db)):
    expense = db.get(Expense, expense_id)
    if expense is None: 
        raise HTTPException(status_code = 404 , detail = "Expense not found")
    db.delete(expense)
    db.commit()