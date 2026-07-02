# import create_engine to establish database connection
from sqlalchemy import create_engine

# to create database sessions
from sqlalchemy.orm import sessionmaker

# import declarative base to create models
from sqlalchemy.orm import declarative_base

# database connection string
DATABASE_URL = "postgresql://postgres:amitojpostgre@localhost/hospital_db_new"


# create database engine
engine = create_engine(DATABASE_URL)

# create sessions
SessionLocal = sessionmaker(bind=engine)

# create base class
Base = declarative_base()


# dependency function
def get_db():

    # create database session
    db = SessionLocal()

    try:

        # use database session
        yield db

    finally:

        # close database session
        db.close()