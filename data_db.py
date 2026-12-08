from sqlalchemy import text
from app.database import engine

with engine.connect() as connection:

    result = connection.execute(
        text("SELECT COUNT(*) FROM public.invoices")
    )

    print("Database connected successfully!")
    print("Total invoices:", result.scalar())