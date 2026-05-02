from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# 1. Define the Database URL
# In a real app, load this from an environment variable!
# Format: postgresql://<username>:<password>@<host>:<port>/<database_name>
SQLALCHEMY_DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://postgres:1234@localhost:5432/e com"
)

# 2. Create the SQLAlchemy Engine
# The engine is the starting point for any SQLAlchemy application.
# It acts as a central source of connections to a particular database.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,  # Automatically reconnect if the database connection drops
    pool_size=5,         # Number of connections to keep open
    max_overflow=10      # How many connections to add if the pool is full
)

# 3. Create a Session Local class
# Each instance of this class will be a database session.
# We set autocommit=False and autoflush=False so we have manual control over transactions.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Define the Base class (if not already defined in your models file)
# All your SQLAlchemy models will inherit from this Base class.
Base = declarative_base()

# 5. The Database Dependency (get_db)
def get_db():
    """
    FastAPI dependency that yields a database session.
    Using 'yield' ensures the database connection is cleanly closed 
    after the HTTP request finishes, even if an error occurs.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()