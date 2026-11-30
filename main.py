
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import StreamingResponse

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Expense
from schemas import ExpenseCreate, ExpenseOut

from analytics import (
    get_expense_dataframe,
    get_summary,
    get_category_breakdown,
    get_monthly_breakdown,
    generate_category_chart,
    generate_monthly_chart
)


app = FastAPI(title="Expense API")


def get_db():

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {"message": "Expense API is running!"}


# CREATE EXPENSE

@app.post("/expenses", response_model=ExpenseOut)
def create_expense(data: ExpenseCreate, db: Session = Depends(get_db)):

    expense = Expense(
        title=data.title,
        amount=data.amount,
        category=data.category
    )

    db.add(expense)
    db.commit()
    db.refresh(expense)

    return expense


# LIST EXPENSES

@app.get("/expenses", response_model=list[ExpenseOut])
def list_expenses(db: Session = Depends(get_db)):

    return db.scalars(select(Expense)).all()


# GET SINGLE EXPENSE

@app.get("/expenses/{expense_id}", response_model=ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db)):

    expense = db.get(Expense, expense_id)

    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    return expense


# UPDATE EXPENSE

@app.put("/expenses/{expense_id}", response_model=ExpenseOut)
def update_expense(
    expense_id: int,
    data: ExpenseCreate,
    db: Session = Depends(get_db)
):

    expense = db.get(Expense, expense_id)

    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    expense.title = data.title
    expense.amount = data.amount
    expense.category = data.category

    db.commit()
    db.refresh(expense)

    return expense


# DELETE EXPENSE

@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):

    expense = db.get(Expense, expense_id)

    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    db.delete(expense)
    db.commit()


# ---------------------------
# ANALYTICS ENDPOINTS
# ---------------------------


# TOTAL EXPENSE SUMMARY

@app.get("/analytics/summary")
def expense_summary(db: Session = Depends(get_db)):

    df = get_expense_dataframe(db)

    return get_summary(df)


# CATEGORY-WISE ANALYSIS

@app.get("/analytics/category")
def category_analysis(db: Session = Depends(get_db)):

    df = get_expense_dataframe(db)

    return get_category_breakdown(df)


# MONTHLY ANALYSIS

@app.get("/analytics/monthly")
def monthly_analysis(db: Session = Depends(get_db)):

    df = get_expense_dataframe(db)

    return get_monthly_breakdown(df)


# CATEGORY PIE CHART

@app.get("/analytics/chart/category")
def category_chart(db: Session = Depends(get_db)):

    df = get_expense_dataframe(db)

    image = generate_category_chart(df)

    return StreamingResponse(
        image,
        media_type="image/png"
    )


# MONTHLY EXPENSE CHART

@app.get("/analytics/chart/monthly")
def monthly_chart(db: Session = Depends(get_db)):

    df = get_expense_dataframe(db)

    image = generate_monthly_chart(df)

    return StreamingResponse(
        image,
        media_type="image/png"
    )
