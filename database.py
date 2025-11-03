"""
Database configuration and session management for Smart Scheduling Demo.
Uses SQLAlchemy with pyodbc to connect to MS SQL Server.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus

# MS SQL Server Connection Configuration
# Update these values with your actual database credentials
DB_SERVER = "MSI"  # e.g., "localhost" or "your-server.database.windows.net"
DB_NAME = "SmartSchedulingDB"
DB_USER = "sa"  # Replace with your database username
DB_PASSWORD = "123"  # Replace with your database password
DB_DRIVER = "ODBC Driver 17 for SQL Server"  # Ensure this driver is installed

# Build connection string for MS SQL Server
connection_string = (
    f"DRIVER={{{DB_DRIVER}}};"
    f"SERVER={DB_SERVER};"
    f"DATABASE={DB_NAME};"
    f"UID={DB_USER};"
    f"PWD={DB_PASSWORD};"
    f"TrustServerCertificate=yes;"
)

# URL-encode the connection string for SQLAlchemy
encoded_connection_string = quote_plus(connection_string)
DATABASE_URL = f"mssql+pyodbc:///?odbc_connect={encoded_connection_string}"

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL query logging during development
    pool_pre_ping=True,  # Enable connection health checks
    pool_size=10,
    max_overflow=20
)

# Create SessionLocal class for database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for SQLAlchemy models
Base = declarative_base()


def get_db():
    """
    Dependency function to get database session.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
