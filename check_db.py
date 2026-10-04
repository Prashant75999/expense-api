from sqlalchemy import inspect, text
from database import engine, Base
import models

print("Tables Base knows about:", list(Base.metadata.tables.keys()))

with engine.connect() as conn:
    print("Connected to database:", conn.execute(text("select current_database()")).scalar())
    print("On port:", conn.execute(text("show port")).scalar())

print("Tables that exist in DB:", inspect(engine).get_table_names())
