
from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from repository import TaskRepository
from service import TaskService, TaskNotFoundError


app = FastAPI()

# Initialize repository and service
repository = TaskRepository()
repository.initialize()

service = TaskService(repository)


# Request models

class TaskCreate(BaseModel):
    title: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None


# API routes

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
    return service.get_all_tasks()


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    try:
        return service.get_task(task_id)

    except TaskNotFoundError as error:
        return JSONResponse(
            status_code=404,
            content={"error": str(error)}
        )


@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate | None = None):
    try:
        title = task.title if task else None
        return service.create_task(title)

    except ValueError as error:
        return JSONResponse(
            status_code=400,
            content={"error": str(error)}
        )


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate | None = None):
    try:
        title = task.title if task else None
        done = task.done if task else None

        return service.update_task(task_id, title, done)

    except TaskNotFoundError as error:
        return JSONResponse(
            status_code=404,
            content={"error": str(error)}
        )

    except ValueError as error:
        return JSONResponse(
            status_code=400,
            content={"error": str(error)}
        )


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    try:
        service.delete_task(task_id)
        return Response(status_code=204)

    except TaskNotFoundError as error:
        return JSONResponse(
            status_code=404,
            content={"error": str(error)}
        )


@app.post("/reset", status_code=204)
def reset_tasks():
    service.reset_tasks()
    return Response(status_code=204)
