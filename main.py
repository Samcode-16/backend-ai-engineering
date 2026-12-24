from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
app = FastAPI()

tasks = [ 
    {"id": 1, "title": "Learn FASTAPI", "done": False},
    {"id": 2, "title": "Build CRUD API", "done": False},
    {"id": 3, "title": "Learn Git", "done": True} ]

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
async def get_tasks():
    return tasks

@app.get("/tasks/{task_id}")
async def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return JSONResponse(status_code=404, content={"error": "Task not found"})

class TaskCreate(BaseModel):
    title: str | None = None

@app.post("/tasks", status_code=201)
async def create_task(task: TaskCreate | None = None):
    if not task or not task.title or not task.title.strip():
        return JSONResponse(status_code=400, content={"error": "Task title is required"})
    
    next_id = max((t["id"] for t in tasks), default = 0)+ 1
    new_task = {
        "id": next_id,
        "title": task.title.strip(),
        "done": False
    }
    tasks.append(new_task)
    return new_task

class TaskUpdate(BaseModel):                                        
        title: str | None = None                                        
        done: bool | None = None  

@app.put("/tasks/{task_id}")
async def update_task(task_id: int, task: TaskUpdate | None = None):
    for t in tasks:
        if t["id"] == task_id:
            if not task or (task.title is None and task.done is None):
                return JSONResponse(status_code=400, content={"error": "At least one field (title or done) is required for update"})
            if task.title is not None:
                if not task.title.strip():
                    return JSONResponse(status_code=400, content={"error": "Task title cannot be empty"})
                t["title"] = task.title.strip()
            if task.done is not None:
                t["done"] = task.done
            return t
    return JSONResponse(status_code=404, content={"error": "Task not found"})

@app.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: int):
    for i, t in enumerate(tasks):
        if t["id"] == task_id:
            del tasks[i]
            return Response(status_code=204)
    return JSONResponse(status_code=404, content={"error": "Task not found"})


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
    