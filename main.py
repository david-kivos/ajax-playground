from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class User(BaseModel):
    id: int
    name: str

users = [
    {"id": 1, "name": "David"},
    {"id": 2, "name": "Jovana"}
]

@app.get("/users")
def get_users():
    return users

@app.post("/users")
def add_users(user: User):
    users.append(user)
    return user