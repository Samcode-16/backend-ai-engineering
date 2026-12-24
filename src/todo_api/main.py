from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------------------------------------------------------------------------
# FastAPI app setup
# ---------------------------------------------------------------------------
app = FastAPI(
    title="To-Do List CRUD API",
    description=(
        "A beginner-friendly To-Do List CRUD API built with FastAPI, uv, "
        "and in-memory storage. Test all endpoints interactively here in Swagger UI."
    ),
    version="0.1.0",
)


# ---------------------------------------------------------------------------
# Helper validation
# ---------------------------------------------------------------------------
def _validate_non_empty_title(value: str) -> str:
    """Trim surrounding whitespace and reject blank task titles."""
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Title cannot be empty or whitespace only.")
    return cleaned


# ---------------------------------------------------------------------------
# Pydantic models (request & response schemas)
# ---------------------------------------------------------------------------
class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])


class ErrorResponse(BaseModel):
    detail: str = Field(..., examples=["Task with id 1 not found."])


class Task(BaseModel):
    """Schema returned for a stored task."""

    id: int = Field(..., examples=[1])
    title: str = Field(..., examples=["Learn FastAPI"])
    done: bool = Field(..., examples=[False])


class TaskCreate(BaseModel):
    """Schema for creating a new task (POST)."""

    title: str = Field(..., description="Short description of the task.")
    done: bool = Field(
        default=False,
        description="Whether the task is finished (true/false).",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"title": "Learn FastAPI", "done": False}]
        }
    )

    @field_validator("title")
    @classmethod
    def check_title_not_empty(cls, value: str) -> str:
        return _validate_non_empty_title(value)


class TaskReplace(BaseModel):
    """Schema for fully replacing an existing task (PUT)."""

    title: str = Field(..., description="New title for the task (required).")
    done: bool = Field(
        ...,
        description="Whether the task is finished: true/false (required).",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"title": "Learn FastAPI", "done": True}]
        }
    )

    @field_validator("title")
    @classmethod
    def check_title_not_empty(cls, value: str) -> str:
        return _validate_non_empty_title(value)


class TaskUpdate(BaseModel):
    """Schema for partially updating a task (PATCH).

    At least one of `title` or `done` must be provided.
    """

    title: str | None = Field(
        default=None,
        description="Updated title for the task (optional).",
    )
    done: bool | None = Field(
        default=None,
        description="Updated completion status: true/false (optional).",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"title": "Finish FastAPI tutorial"},
                {"done": True},
                {"title": "Finish FastAPI tutorial", "done": True},
            ]
        }
    )

    @field_validator("title")
    @classmethod
    def check_title_not_empty(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_non_empty_title(value)


# Reusable path parameter validator so IDs must be positive integers (1, 2, 3...)
TaskIdPath = Annotated[
    int,
    Path(..., gt=0, description="ID of the task (must be a positive integer)."),
]


# ---------------------------------------------------------------------------
# In-memory storage (resets whenever the server restarts)
# ---------------------------------------------------------------------------
tasks_db: dict[int, Task] = {}
next_id: int = 1


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    tags=["Health"],
    summary="Health check",
    responses={200: {"description": "API is running and healthy."}},
)
def health_check() -> HealthResponse:
    """Check if the API server is running."""
    return HealthResponse(status="ok")


@app.get(
    "/tasks",
    response_model=list[Task],
    status_code=status.HTTP_200_OK,
    tags=["Tasks"],
    summary="Get all tasks",
    responses={200: {"description": "List of all tasks (empty list if none exist)."}},
)
def get_all_tasks() -> list[Task]:
    """Return every task currently stored in memory."""
    return list(tasks_db.values())


@app.get(
    "/tasks/{task_id}",
    response_model=Task,
    status_code=status.HTTP_200_OK,
    tags=["Tasks"],
    summary="Get a particular task",
    responses={
        200: {"description": "The requested task was found."},
        404: {"model": ErrorResponse, "description": "Task not found."},
        422: {"description": "Invalid task_id (must be a positive integer)."},
    },
)
def get_task(task_id: TaskIdPath) -> Task:
    """Return a single task by its ID."""
    task = tasks_db.get(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found.",
        )
    return task


@app.post(
    "/tasks",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
    summary="Create a new task",
    responses={
        201: {"description": "Task created successfully."},
        422: {"description": "Validation error (missing/blank title or invalid done value)."},
    },
)
def create_task(payload: TaskCreate) -> Task:
    """Create a new task with a `title` and optional `done` status (defaults to `false`)."""
    global next_id

    task = Task(id=next_id, title=payload.title, done=payload.done)
    tasks_db[next_id] = task
    next_id += 1
    return task


@app.put(
    "/tasks/{task_id}",
    response_model=Task,
    status_code=status.HTTP_200_OK,
    tags=["Tasks"],
    summary="Replace a task (full update)",
    responses={
        200: {"description": "Task replaced successfully."},
        404: {"model": ErrorResponse, "description": "Task not found."},
        422: {"description": "Validation error (both title and done are required and valid)."},
    },
)
def replace_task(task_id: TaskIdPath, payload: TaskReplace) -> Task:
    """Replace both `title` and `done` of an existing task.

    Use PUT when sending the complete task object; use PATCH for partial updates.
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found.",
        )

    updated_task = Task(id=task_id, title=payload.title, done=payload.done)
    tasks_db[task_id] = updated_task
    return updated_task


@app.patch(
    "/tasks/{task_id}",
    response_model=Task,
    status_code=status.HTTP_200_OK,
    tags=["Tasks"],
    summary="Update a task (partial update)",
    responses={
        200: {"description": "Task updated successfully."},
        400: {
            "model": ErrorResponse,
            "description": "Both 'title' and 'done' are empty/missing.",
        },
        404: {"model": ErrorResponse, "description": "Task not found."},
        422: {"description": "Validation error (blank title, invalid done value, or invalid ID)."},
    },
)
def update_task(task_id: TaskIdPath, payload: TaskUpdate) -> Task:
    """Partially update a task's `title`, `done`, or both.

    At least one field must be provided.
    """
    if payload.title is None and payload.done is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one of 'title' or 'done' must be provided to update a task.",
        )

    existing_task = tasks_db.get(task_id)
    if existing_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found.",
        )

    # Check `is not None` (not truthiness) so `done=False` still updates the task.
    new_title = payload.title if payload.title is not None else existing_task.title
    new_done = payload.done if payload.done is not None else existing_task.done

    updated_task = Task(id=task_id, title=new_title, done=new_done)
    tasks_db[task_id] = updated_task
    return updated_task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tasks"],
    summary="Delete a task",
    responses={
        204: {"description": "Task deleted successfully (no response body)."},
        404: {"model": ErrorResponse, "description": "Task not found."},
        422: {"description": "Invalid task_id (must be a positive integer)."},
    },
)
def delete_task(task_id: TaskIdPath) -> Response:
    """Delete a task by its ID."""
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found.",
        )

    del tasks_db[task_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
