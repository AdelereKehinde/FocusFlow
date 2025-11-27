# copy tag
import os
import json
from fastapi import FastAPI, Request, Form, status, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from models import Base, User, Todo
from passlib.context import CryptContext
import datetime

# CONFIG
SECRET = os.environ.get("SECRET_KEY", "change_this_secret")
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./todos.db")
PWD_CTX = CryptContext(schemes=["bcrypt"], deprecated="auto")

# DB setup
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=SECRET)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# make sure tables exist
Base.metadata.create_all(bind=engine)

# in-memory websocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active_connections.append(ws)
    def disconnect(self, ws: WebSocket):
        if ws in self.active_connections:
            self.active_connections.remove(ws)
    async def broadcast(self, message: dict):
        living = []
        for conn in list(self.active_connections):
            try:
                await conn.send_json(message)
                living.append(conn)
            except Exception:
                pass
        self.active_connections = living

manager = ConnectionManager()

# helpers
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def current_user(request: Request):
    user = None
    uid = request.session.get("user_id")
    if uid:
        db = SessionLocal()
        user = db.query(User).get(uid)
        db.close()
    return user

# ROUTES
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    user = current_user(request)
    db = SessionLocal()
    todos = db.query(Todo).order_by(Todo.created_at.desc()).all()
    db.close()
    if user and user.is_admin:
        return templates.TemplateResponse("todos.html", {"request": request, "todos": todos, "user": user})
    else:
        return templates.TemplateResponse("view_only.html", {"request": request, "todos": todos, "user": user})

@app.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})

@app.post("/login")
async def login_post(request: Request, username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()
    user = db.query(User).filter_by(username=username).first()
    if user and PWD_CTX.verify(password, user.password_hash):
        request.session["user_id"] = user.id
        db.close()
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    db.close()
    return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=status.HTTP_302_FOUND)

# Admin-only create
@app.post("/create")
async def create_todo(request: Request, title: str = Form(...), description: str = Form(""), owner_id: int = Form(None)):
    user = current_user(request)
    if not user or not user.is_admin:
        return RedirectResponse("/", status_code=status.HTTP_303_SEE_OTHER)
    db = SessionLocal()
    todo = Todo(title=title, description=description, done=False, owner_id=user.id)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    db.close()
    await manager.broadcast({"action":"create","todo":{
        "id": todo.id,
        "title": todo.title,
        "description": todo.description,
        "done": todo.done,
        "created_at": todo.created_at.isoformat()
    }})
    return RedirectResponse("/", status_code=status.HTTP_302_FOUND)

@app.post("/toggle/{todo_id}")
async def toggle_todo(request: Request, todo_id: int):
    user = current_user(request)
    if not user or not user.is_admin:
        return RedirectResponse("/", status_code=status.HTTP_303_SEE_OTHER)
    db = SessionLocal()
    todo = db.query(Todo).get(todo_id)
    if todo:
        todo.done = not todo.done
        todo.updated_at = datetime.datetime.utcnow()
        db.commit()
        data = {"id": todo.id, "done": todo.done}
        await manager.broadcast({"action":"toggle","todo":data})
    db.close()
    return RedirectResponse("/", status_code=status.HTTP_302_FOUND)

@app.post("/delete/{todo_id}")
async def delete_todo(request: Request, todo_id: int):
    user = current_user(request)
    if not user or not user.is_admin:
        return RedirectResponse("/", status_code=status.HTTP_303_SEE_OTHER)
    db = SessionLocal()
    todo = db.query(Todo).get(todo_id)
    if todo:
        db.delete(todo)
        db.commit()
        await manager.broadcast({"action":"delete","todo":{"id":todo_id}})
    db.close()
    return RedirectResponse("/", status_code=status.HTTP_302_FOUND)

@app.post("/edit/{todo_id}")
async def edit_todo(request: Request, todo_id: int, title: str = Form(...), description: str = Form("")):
    user = current_user(request)
    if not user or not user.is_admin:
        return RedirectResponse("/", status_code=status.HTTP_303_SEE_OTHER)
    db = SessionLocal()
    todo = db.query(Todo).get(todo_id)
    if todo:
        todo.title = title
        todo.description = description
        todo.updated_at = datetime.datetime.utcnow()
        db.commit()
        await manager.broadcast({"action":"edit","todo":{
            "id": todo.id,
            "title": todo.title,
            "description": todo.description,
            "done": todo.done,
            "updated_at": todo.updated_at.isoformat()
        }})
    db.close()
    return RedirectResponse("/", status_code=status.HTTP_302_FOUND)

# Websocket endpoint for live updates
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            await ws.receive_text()  # we don't expect messages; keep connection open
    except WebSocketDisconnect:
        manager.disconnect(ws)
