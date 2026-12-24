# To-Do List CRUD API (FastAPI + uv)

A simple, beginner-friendly To-Do List CRUD API built with **FastAPI**, **Python**, and **uv**, using **in-memory storage** (data resets whenever the server restarts).

Each task has:
- `id` (`int`) — auto-generated positive integer
- `title` (`str`) — non-empty task description (leading/trailing spaces are trimmed)
- `done` (`bool`) — `true` if completed, `false` otherwise

## Project Structure

```text
CRUD_AI_assignment/
├── pyproject.toml
├── uv.lock
├── src/
│   └── todo_api/
│       ├── __init__.py    # Exports app and `run()` server entrypoint
│       └── main.py        # FastAPI app, schemas, in-memory store, and CRUD endpoints
└── tests/
    └── test_main.py       # Tests for every endpoint and status code
```

## Setup & Run

Install dependencies (if cloning fresh):

```powershell
uv sync
```

Start the API server:

```powershell
uv run todo-api
```

Or run Uvicorn directly:

```powershell
uv run uvicorn todo_api.main:app --reload
```

Open Swagger UI in your browser to test all endpoints interactively:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Endpoints & Status Codes

| Method | Path | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Check if the API is running | `200` |
| `GET` | `/tasks` | Get all tasks | `200` |
| `GET` | `/tasks/{task_id}` | Get a single task by ID | `200`, `404`, `422` |
| `POST` | `/tasks` | Create a new task (`done` defaults to `false`) | `201`, `422` |
| `PUT` | `/tasks/{task_id}` | Replace a task (`title` and `done` both required) | `200`, `404`, `422` |
| `PATCH` | `/tasks/{task_id}` | Partially update `title`, `done`, or both (at least one required) | `200`, `400`, `404`, `422` |
| `DELETE` | `/tasks/{task_id}` | Delete a task by ID | `204`, `404`, `422` |

### Status Code Quick Guide

- **`200 OK`** — Request succeeded (`GET`, `PUT`, `PATCH`).
- **`201 Created`** — New task created (`POST`).
- **`204 No Content`** — Task deleted; response has no body (`DELETE`).
- **`400 Bad Request`** — `PATCH` body has neither `title` nor `done` filled (`{}` or `{"title": null, "done": null}`).
- **`404 Not Found`** — No task exists with that `task_id`.
- **`422 Unprocessable Content`** — Validation failed (missing required field, blank/whitespace-only `title`, non-boolean `done`, or non-positive/non-integer `task_id`).

## Example Request Bodies

**Create (`POST /tasks`)**
```json
{
  "title": "Learn FastAPI",
  "done": false
}
```

**Full Replace (`PUT /tasks/1`)**
```json
{
  "title": "Learn FastAPI",
  "done": true
}
```

**Partial Update (`PATCH /tasks/1`)**
```json
{ "done": true }
```
or
```json
{ "title": "Updated title" }
```
Sending `{}` or `{"title": null, "done": null}` returns `400 Bad Request` with:
```json
{
  "detail": "At least one of 'title' or 'done' must be provided to update a task."
}
```

## Run Tests

```powershell
uv run pytest -v
```
