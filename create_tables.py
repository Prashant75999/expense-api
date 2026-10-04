from database import Base, engine
import models  # registers Expense with Base

Base.metadata.create_all(bind=engine)
print("Tables created")