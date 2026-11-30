import io

import pandas as pd 
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from sqlalchemy import select
from models import Expense

def get_expense_dataframe(db):
    expenses = db.scalars(select(Expense)).all()

    data = [
        {
            "title": expense.title,
            "amount": float(expense.amount),
            "category": expense.category,
            "created_at": expense.created_at
        }
        for expense in expenses
    ]

    return pd.DataFrame(data)

def get_summary(df):

    if df.empty:
        return {
            "total_expenses": 0,
            "number_of_expenses":0,
            "average_expense":0
        }

    return{
        "total_expenses": round(df["amount"].sum(),2),
        "number_of_expenses": len(df),
        "average_expense": round(df["amount"].mean(),2)
    }

def get_category_breakdown(df):
    if df.empty:
        return[]
    result = (df.groupby("category")["amount"]
              .agg(["sum","count"])
              .reset_index()
    )

    return [
        {
            "category":row["category"],
            "total":round(row["sum"],2),
            "count":int(row["count"])
        }
        for _, row in result.iterrows()
    ]

def get_monthly_breakdown(df):
    if df.empty:
        return[]

    df = df.copy()

    df["month"] = pd.to_datetime(
        df["created_at"]
    ).dt.to_period("M").astype(str)

    result = (
        df.groupby("month")["amount"]
        .sum()
        .reset_index()
        .sort_values("month")
    )

    return [
        {
            "month": row["month"],
            "total":round(row["amount"], 2)
        }
        for _, row in result.iterrows()
    ]

def generate_category_chart(df):
    fig,ax= plt.subplots(figsize=(7,5))

    if df.empty:
        ax.text(0.5,0.5,"No expense data yet",
                ha = "center",va = "center")
        ax.axis("off")
    else:
        category_data = (
            df.groupby("category")["amount"].sum()
        )

        ax.pie(
            category_data,
            labels=category_data.index,
            autopct="%1.1f%%",
            startangle=90
        )
        ax.set_title("Expenses by category")

    buffer = io.BytesIO()

    fig.savefig(buffer,format = "png",bbox_inches="tight")

    plt.close(fig)
    buffer.seek(0)
    return buffer

def generate_monthly_chart(df):
    fig,ax = plt.subplots(figsize=(9,5))
    if df.empty:
        ax.text(0.5,0.5,"No expense done yet",
                ha = "center",va= "center")

        ax.axis("off")
    else:
        montly_data = get_monthly_breakdown(df)

        months = [item["month"] for item in montly_data]
        amounts = [item["total"] for item in montly_data]

        ax.plot(months,amounts,marker="o")

        ax.set_title("Monthly Expense trend")
        ax.set_xlabel("Month")
        ax.set_ylabel("Amount spent")

        plt.xticks(rotation = 45)
    ax.grid(True,alpha = 0.3)
    buffer = io.BytesIO()
    fig.savefig(buffer,format = "png",bbox_inches="tight")
    plt.close()
    buffer.seek(0)
    return buffer