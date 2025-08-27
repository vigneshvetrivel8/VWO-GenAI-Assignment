# File: database.py
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, func
from sqlalchemy.orm import sessionmaker
# from sqlalchemy.ext.declardeclarative_base import declarative_base
from sqlalchemy.ext.declarative import declarative_base
import os

# Define the database file path
DATABASE_URL = "sqlite:///./analysis_results.db"

# Create the SQLAlchemy engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Create a session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for declarative models
Base = declarative_base()

# Define the data model for storing analysis results
class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(String, primary_key=True, index=True) # This will be the task_id from Celery
    status = Column(String, default="PENDING")
    original_filename = Column(String)
    query = Column(String)
    analysis_result = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())

# Function to create the database and table
def create_db_and_tables():
    if not os.path.exists("./analysis_results.db"):
        Base.metadata.create_all(bind=engine)

#################################################################################################################
# # File: database.py
# from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, func
# from sqlalchemy.orm import sessionmaker
# from sqlalchemy.ext.declarative import declarative_base
# import os

# # --- MODIFICATION START ---
# # Get the absolute path of the directory where this file is located
# # This makes the path unambiguous for WSL
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# DB_PATH = os.path.join(BASE_DIR, "analysis_results.db")

# # Define the database file path using the new absolute path
# DATABASE_URL = f"sqlite:///{DB_PATH}"
# # --- MODIFICATION END ---

# # Create the SQLAlchemy engine
# engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# # Create a session factory
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# # Base class for declarative models
# Base = declarative_base()

# # Define the data model for storing analysis results
# class AnalysisResult(Base):
#     __tablename__ = "analysis_results"

#     id = Column(String, primary_key=True, index=True) # This will be the task_id from Celery
#     status = Column(String, default="PENDING")
#     original_filename = Column(String)
#     query = Column(String)
#     analysis_result = Column(Text, nullable=True)
#     error_message = Column(Text, nullable=True)
#     created_at = Column(DateTime, default=func.now())

# # Function to create the database and table
# def create_db_and_tables():
#     # We no longer need the os.path.exists check because create_all handles it
#     Base.metadata.create_all(bind=engine)