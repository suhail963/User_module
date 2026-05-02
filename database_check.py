from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql://postgres:1234@localhost:5432/e com"

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("DB is CONNECTED ✔", result.scalar())
except Exception as e:
    print("DB CONNECTION FAILED ❌")
    print(e)