# import Basemodel
from pydantic import BaseModel


# Registration schema
class RegisterSchema(BaseModel):

    # age
    age: int

    # username
    username: str


    # password
    password : str
    
    # gender
    gender: str

    # role
    role: str

    # patient name
    patient_name: str

    # blood group
    blood_group: str

    # mobile no
    mobile: str

    # email address
    email: str


# login schema
# moved out of RegisterSchema so it can be imported directly
class LoginSchema(BaseModel):

    # username
    username: str

    # password
    password: str

# Profile Update schema
class UpdateProfileSchema(BaseModel):

    # patient name 
    patient_name : str

    # age
    age : int

    # gender
    gender : str

    # blood group 
    blood_group : str

    # mobile 
    mobile : str 

    # email
    email : str 
    