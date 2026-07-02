import os

# import fastapi
from fastapi import FastAPI

# import depends
from fastapi import Depends

# import HTTPException
from fastapi import HTTPException

# import database session
from sqlalchemy.orm import Session

# import password hashing
from passlib.context import CryptContext

# import jwt
from jose import jwt

# import datetime, timedelta, timezone (all come from the built-in datetime module)
from datetime import datetime, timedelta, timezone

# import database connection
from database import engine

# import dependency
from database import get_db

# import base
from database import Base

# import model
from models import Patient

# import schemas
from schemas import RegisterSchema
from schemas import LoginSchema

# create FastAPI application
app = FastAPI()


# create database tables
Base.metadata.create_all(bind=engine)

# create password hashing object
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# secret key
# read from an environment variable instead of hardcoding it in source
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "hospital_secret_key")

# algorithm
ALGORITHM = "HS256"

# token expiry time
ACCESS_TOKEN_EXPIRE_MINUTES = 30
# the jwt ACCESS token will remain valid for 30 min after it is generated


# create a function to generate a JWT access token
def create_access_token(data: dict):

    # make a copy of the user data (payload)
    # create a copy so we can safely add the expiry time without changing the original data
    to_encode = data.copy()

    # calculate the token expiry time
    # current UTC time + token expiry duration (e.g. , 30 minutes)
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # add the expiry time to the payload
    # after this time , the token will no longer be valid
    to_encode.update({"exp": expire})

    # generate the JWT token
    # the payload is digitally signed using the secret key and algo
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    # return the generated JWT token to the user
    # this token will be used to access protected APIs
    return token


# create endpoint for patient registration
@app.post("/register")
def register_user(user: RegisterSchema, db: Session = Depends(get_db)):

    # verify user
    existing_user = db.query(Patient).filter(Patient.username == user.username).first()

    # check user
    if existing_user:

        # raise exception
        raise HTTPException(status_code=400, detail="Username Already Exists")

    # hashed password
    hashed_password = pwd_context.hash(user.password)

    # create patient object
    new_user = Patient(
        username=user.username,
        password=hashed_password,
        role=user.role,
        patient_name=user.patient_name,
        age=user.age,
        gender=user.gender,
        blood_group=user.blood_group,
        mobile=user.mobile,
        email=user.email,
    )

    # add user
    db.add(new_user)

    # commit changes
    db.commit()

    # refresh object
    db.refresh(new_user)

    # return response
    return {"message": "Patient Registered Successfully"}


# create endpoint for patient login
@app.post("/login")
def login_user(user: LoginSchema, db: Session = Depends(get_db)):

    # verify username
    existing_user = db.query(Patient).filter(Patient.username == user.username).first()

    # check username
    if not existing_user:

        # raise exception
        raise HTTPException(status_code=404, detail="User Not Found")

    # verify password
    if not pwd_context.verify(user.password, existing_user.password):

        # raise exception
        raise HTTPException(status_code=401, detail="Invalid Password")

    # create payload
    payload = {"sub": existing_user.username, "role": existing_user.role}

    # generate JWT token using the payload
    access_token = create_access_token(payload)

    # return the generated JWT token , and specify that use this token in the Authorization header with the Bearer prefix
    return {"access_token": access_token, "token_type": "bearer"}

# this API verifies the user's login credentials , creates a JWT token containing the user's details , and returns the token for accessing protected APIs which we will create later 






# As per DAY 2
# import jwt error , which is used to catch invalid jwt tokens(wrong, expired , modified)
from jose import JWTError

# import bearer authentication , reads the authorization headerr(Authorization : Bearer eyjklhg....)
from fastapi.security import HTTPBearer

# import authorization credentials , sotres the token send by the user
from fastapi.security import HTTPAuthorizationCredentials

# create bearer object , as it automatically extracts (Bearer eyjbjhjk...)
security = HTTPBearer()

# function to verify the JWT token received in the Authorization header
def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    # Depends(security) , automatically extracts the token from the request header , while
    # credentials , stores the Authorization header containing the bearer token

    try:
        # try to validate the token

        token = credentials.credentials
        # extract only the JWT token from the Authorization header , e.g. , "Bearer < token>" -> "<token>"

        # decode token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        # verify the token using the secret key and the algo if valid , extract the user information(payload)

        return payload
    # return the decoded user information stored inside the token


    except JWTError:
        # execute if the token is invalid , expired or has been modified

        raise HTTPException(status_code=401, detail= "Invalid Token")
    # return an unauthorized access error 

# this function extracts the JWT token from the authorization header , verifies it , and returns the user information if the token is valid .


# create a protected API endpoint 
@app.get("/protected")

def protected_route(payload : dict = Depends(verify_token)):
    # it allow access only after the JWT token is successfully verified and payload contains the user
    # information extracted from the token

    # return response
    return {"message" : "Access Granted", "payload" : payload}

# now , go to the postman and verify it where it means your JWT token is valid , the user vivek123 is authenticated,
# has the role Patient , and the token will expire at the specified time (exp).


# create endpoint for patient profile 

@app.get("/profile")

# create function
def get_profile(payload : dict = Depends(verify_token), db : Session = Depends(get_db)):

    # extract the username stored inside the JWT
    username = payload["sub"]

    # verify user , find the logged in user's record
    existing_user = db.query(Patient).filter(Patient.username == username).first()

    # check user
    if not existing_user:

        # raise exception
        raise HTTPException(status_code= 404 , detail= "User Not Found")
    
    # return response , user details 
    return {
        "id" : existing_user.id,

        "username" : existing_user.username,

        "role" : existing_user.role,

        "patient_name" : existing_user.patient_name,

        "age" : existing_user.age,

        "gender" : existing_user.gender,

        "blood_group" : existing_user.blood_group,

        "mobile" : existing_user.mobile,

        "email" : existing_user.email 
    }

# /protected only verifies the JWT token , whereas /profile also needs to query the database,
# so it requires db : Session = Depends(get_db)


from schemas import UpdateProfileSchema


# create endpoint for updating profile 
@app.put("/update_profile")

# create function
def update_profile(updated_user : UpdateProfileSchema , payload : dict = Depends(verify_token), db : Session = Depends(get_db)):

    # extract the username stored in the JWT
    username = payload["sub"]

    # verify user , find the logged-in user's record 
    existing_user = db.query(Patient).filter(Patient.username == username).first()

    # check user
    if not existing_user:

        # raise exception
        raise HTTPException(status_code= 404 , detail= "User Not Found")
    
    # update patient name
    existing_user.patient_name = updated_user.patient_name

    # update age 
    existing_user.age = updated_user.age

    # update gender
    existing_user.gender = updated_user.gender

    # update blood_group
    existing_user.blood_group = updated_user.blood_group

    # update mobile 
    existing_user.mobile = updated_user.mobile

    # update email
    existing_user.email = updated_user.email


    # commit changes
    db.commit()

    # refresh object
    db.refresh(existing_user)

    # return response 
    return {"message" : "Profile Updated Successfully"}





