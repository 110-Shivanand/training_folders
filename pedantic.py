from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# Pydantic model
class User(BaseModel):
    name: str
    age: int

@app.post("/user")
def create_user(user: User):
    return {
        "message": "User created successfully",
        "data": user
    }