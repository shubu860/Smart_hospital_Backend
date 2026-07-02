# import required SQLAlchemy columns
from sqlalchemy import Column, Integer, String

# import Base Class
from database import Base


# create a class named Patient that defines the structure of the hospital_users table
class Patient(Base):

    # table name
    __tablename__ = "hospital_users"

    # primary key
    id = Column(Integer, primary_key=True, index=True)

    # index = True creates a database index that speeds up searching and retrieving records from that column

    # username
    username = Column(String, unique=True, nullable=False)

    # password
    password = Column(String, nullable=False)

    # role
    role = Column(String, nullable=False)

    # patient full name
    patient_name = Column(String, nullable=False)

    # patient age
    age = Column(Integer)

    # gender
    gender = Column(String)

    # blood group
    blood_group = Column(String)

    # mobile no
    mobile = Column(String)

    # email address
    email = Column(String)