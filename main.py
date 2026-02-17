from fastapi import Body, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import asyncio

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class User(BaseModel):
    id: int
    name: str

users = [
    {"id": 1, "name": "David"},
    {"id": 2, "name": "Jovana"}
]

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()

@app.websocket("/ws/users")
async def websocket_users(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/users")
def get_users():
    return users

@app.post("/users")
async def add_user(user: User):
    users.append(user.model_dump())
    await manager.broadcast({"updated": True, "users": users})
    return user

@app.delete("/users/{id}")
async def delete_user(id: int):
    for user in users:
        if user["id"] == id:
            users.remove(user)
            await manager.broadcast({"updated": True, "users": users})
            return {"message": "User deleted."}
    raise HTTPException(status_code=404, detail=f"User with {id} does not exist.")

last_users = users.copy()

# @app.get("/users/changes")
# async def users_changes():
#     global last_users
#     timeout = 5
#     check_interval = 1
#     waited = 0
    
#     while waited < timeout:
#         if users != last_users:
#             last_users = users.copy()
#             return {"updated": True, "users": users}
#         await asyncio.sleep(check_interval)
#         waited += check_interval
        
#     return {"updated": False, "users": users}

# @app.post("/users/changes")
# async def users_changes_post(last_users: list[dict] = Body(...)):
#     timeout = 12
#     check_interval = 3
#     waited = 0
#     print("last_users: ", last_users)
#     print("users: ", users)
    
#     while waited < timeout:
#         if users != last_users:
#             return {"updated": True, "users": users}
#         await asyncio.sleep(check_interval)
#         waited += check_interval
        
#     return {"updated": False, "users": users}