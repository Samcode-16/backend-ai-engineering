from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parent / "tasks.db"
print("DATABASE PATH:", DB_PATH)

app = FastAPI()

tasks = [ 
    {"id": 1, "title": "Learn FASTAPI", "done": False},
    {"id": 2, "title": "Build CRUD API", "done": False},
    {"id": 3, "title": "Learn Git", "done": True} ]

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def row_to_task(row: sqlite3.Row) -> dict:                                                             
    return {                                                                                           
        "id": row["id"],                                                                               
        "title": row["title"],                                                                         
        "done": bool(row["done"]),                                                                     
    }

def initialize_database():
    with get_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
                    CHECK(done IN (0, 1))
            )
        """)

        count = conn.execute(
            "SELECT COUNT(*) FROM tasks"
        ).fetchone()[0]

        if count == 0:
            sample_tasks = [
                (1, "Learn FASTAPI", 0),
                (2, "Build CRUD API", 0),
                (3, "Learn Git", 1)
            ]

            conn.executemany("""
                INSERT INTO tasks (id, title, done)
                VALUES (?, ?, ?)
            """, sample_tasks)

initialize_database()

@app.get("/")
async def root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/tasks")                                                                                     
def get_tasks():                                                                                       
    with get_db() as conn:                                                                             
        rows = conn.execute(                                                                           
            "SELECT id, title, done FROM tasks ORDER BY id"                                            
        ).fetchall()                                                                                   
    return [row_to_task(row) for row in rows]

@app.get("/tasks/{task_id}")
async def get_task(task_id: int):
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, title, done FROM tasks WHERE id = ?", 
            (task_id,),
        ).fetchone()
    if row is None:
        return JSONResponse(status_code=404, content={"error": "Task not found"})
    return row_to_task(row)

class TaskCreate(BaseModel):
    title: str | None = None

@app.post("/tasks", status_code=201)
async def create_task(task: TaskCreate | None = None):
    if not task or not task.title or not task.title.strip():
        return JSONResponse(status_code=400, content={"error": "Task title is required"})
    
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (title, done) VALUES (?, ?)
            """,
            (task.title.strip(), 0)
        )
        new_task_id = cursor.lastrowid

        row = conn.execute(
            """
            SELECT id, title, done FROM tasks WHERE id = ?
            """,
            (new_task_id,)
        ).fetchone()
    return row_to_task(row)

class TaskUpdate(BaseModel):                                        
        title: str | None = None                                        
        done: bool | None = None  

@app.put("/tasks/{task_id}")
async def update_task(task_id: int, task: TaskUpdate | None = None):
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT id, title, done FROM tasks WHERE id = ?
            """,
            (task_id,)
        ).fetchone()

        if row is None:
            return JSONResponse(status_code=404, content={"error": "Task not found"})

        if not task or (task.title is None and task.done is None):
            return JSONResponse(status_code=400, content={"error": "Atleast one field (title or done) must be provided for update"})

        if task.title is not None and not task.title.strip():
            return JSONResponse(status_code=400, content={"error": "Task title cannot be empty"})

        new_title = (task.title.strip() if task.title is not None else row["title"])
        new_done = int(task.done) if task.done is not None else row["done"]

        conn.execute(
            """
            UPDATE tasks
            SET title = ?, done = ?
            WHERE id = ?
            """,
            (new_title, new_done, task_id)
        )

        updated_row = conn.execute(
            """
            SELECT id, title, done FROM tasks WHERE id = ?
            """,
            (task_id,)
        ).fetchone()
    return row_to_task(updated_row)

@app.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: int):
    with get_db() as conn:
        cursor = conn.execute(
            """
            DELETE FROM tasks WHERE id = ?
            """,
            (task_id,)
        )

        if cursor.rowcount == 0:
            return JSONResponse(status_code=404, content={"error": "Task not found"})
        return Response(status_code=204)


def default_tasks() -> list[dict]:                                                   
    return [                                                                         
        {"id": 1, "title": "Learn FASTAPI", "done": False},                          
        {"id": 2, "title": "Build CRUD API", "done": False},                         
        {"id": 3, "title": "Learn Git", "done": True},                               
    ]                                                                                
                                                                                         
tasks = default_tasks()

@app.post("/reset", status_code=204)
async def reset_tasks():
    tasks[:] = default_tasks()
    return Response(status_code=204)

