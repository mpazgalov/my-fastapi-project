from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import os
from typing import Optional

app = FastAPI(title="ToDo Service with SQLite")

# ===== Модель для создания задачи =====
class TodoItem(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

# ===== Модель для изменения задачи =====
class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

# ===== Подключение к SQLite =====
DATABASE = os.getenv("DATABASE_PATH", "data/todo.db")
folder = os.path.dirname(DATABASE)
if folder:
    os.makedirs(folder, exist_ok=True)

conn = sqlite3.connect(DATABASE, check_same_thread=False)
cur = conn.cursor()

# ===== Создаем таблицу, если её нет =====
cur.execute("""
CREATE TABLE IF NOT EXISTS todos (    
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    completed INTEGER DEFAULT 0
)
""")
conn.commit()

# ===== POST /items =====
@app.post("/items", status_code=201)
def create_item(item: TodoItem):
    cur.execute(
        "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
        (item.title, item.description, int(item.completed))
    )
    conn.commit()
    item_id = cur.lastrowid

    return {
        "id": item_id,
        "title": item.title,
        "description": item.description,
        "completed": item.completed
    }

# ===== GET /items =====
@app.get("/items")
def get_items():
    cur.execute("SELECT id, title, description, completed FROM todos")
    rows = cur.fetchall()

    return [
        {
            "id": row[0],
            "title": row[1],
            "description": row[2],
            "completed": bool(row[3])
        }
        for row in rows
    ]

# ===== GET /items/{item_id} =====
@app.get("/items/{item_id}")
def get_item(item_id: int):
    cur.execute(
        "SELECT id, title, description, completed FROM todos WHERE id = ?",
        (item_id,)
    )
    row = cur.fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")

    return {
        "id": row[0],
        "title": row[1],
        "description": row[2],
        "completed": bool(row[3])
    }

# ===== PUT /items/{item_id} =====
@app.put("/items/{item_id}")
def update_item(item_id: int, item: TodoUpdate):
    cur.execute(
        "SELECT id, title, description, completed FROM todos WHERE id = ?",
        (item_id,)
    )
    row = cur.fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")

    new_title = item.title if item.title is not None else row[1]
    new_description = item.description if item.description is not None else row[2]
    new_completed = item.completed if item.completed is not None else bool(row[3])

    cur.execute(
        "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
        (new_title, new_description, int(new_completed), item_id)
    )
    conn.commit()

    return {
        "id": item_id,
        "title": new_title,
        "description": new_description,
        "completed": new_completed
    }

# ===== DELETE /items/{item_id} =====
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    cur.execute("DELETE FROM todos WHERE id = ?", (item_id,))
    conn.commit()

    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Item not found")

    return {"message": "Item deleted"}

# ===== GET /health =====
@app.get("/health")
def health():
    return {"status": "ok"}

# ===== GET /ready =====
@app.get("/ready")
def ready():
    try:
        cur.execute("SELECT 1")
        cur.fetchone()
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail="Database is not available")

    return {"status": "ready"}