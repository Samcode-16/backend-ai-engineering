# Task API (CRUD Assignment)

A lightweight REST API built with **FastAPI** for managing a list of tasks with full CRUD operations (`GET`, `POST`, `PUT`, `DELETE`). Tasks are stored in memory (seeded with 3 sample tasks and reset when the server restarts), with input validation and proper HTTP status codes (`200`, `201`, `204`, `400`, `404`).

## Install & Run

Requires [uv](https://docs.astral.sh/uv/) (Python `>=3.13`). One command installs dependencies into `.venv` and starts the dev server:

```bash
uv run fastapi dev main.py
```

- API base URL: `http://127.0.0.1:8000`
- Interactive Swagger UI: `http://127.0.0.1:8000/docs`

## Endpoints

| Method | Path | Request Body | Status Codes | Description |
|---|---|---|---|---|
| `GET` | `/` | — | `200` | API metadata (`name`, `version`, `endpoints`) |
| `GET` | `/health` | — | `200` | Health check (`{"status": "ok"}`) |
| `GET` | `/tasks` | — | `200` | List all tasks |
| `GET` | `/tasks/{task_id}` | — | `200`, `404` | Get a single task by ID |
| `POST` | `/tasks` | `{"title": "Buy milk"}` | `201`, `400` | Create a new task (`done` defaults to `false`; rejects missing/blank `title`) |
| `PUT` | `/tasks/{task_id}` | `{"title": "...", "done": true}` (either or both fields) | `200`, `400`, `404` | Update a task's title and/or completion status |
| `DELETE` | `/tasks/{task_id}` | — | `204`, `404` | Delete a task by ID (returns empty body on success) |

## Sample `curl -i` Output

Creating a task via `curl.exe` on Windows PowerShell 5.1:

```powershell
curl.exe -i -X POST http://127.0.0.1:8000/tasks -H "Content-Type:application/json" --% -d "{\"title\":\"Buy milk\"}"
```

```http
HTTP/1.1 201 Created
date: Thu, 24 Dec 2026 07:19:09 GMT
server: uvicorn
content-length: 40
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

> **Windows PowerShell tip:** In PowerShell 5.1, `curl` is aliased to `Invoke-WebRequest`, and unescaped quotes get stripped/split when passed to `curl.exe`. Either use `--%` as shown above or pipe the JSON string:
>
> ```powershell
> '{"title":"Buy milk"}' | curl.exe -i -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" --data-binary "@-"
> ```

![curl POST /tasks 201 Created](assets/curl-post-tasks-201.png)

## Mortality Experiment

After creating two new tasks (`id: 4` and `id: 5`), restarting the server and calling `GET /tasks` returned only the original 3 seeded tasks, the newly created tasks disappeared. This happens because `tasks` is stored in a plain Python list in RAM, which is wiped when the server process stops and re-initialized from scratch on startup instead of being persisted to a database or disk.

## Swagger UI Screenshots

### API Overview & `GET /tasks`
![Swagger UI overview and GET /tasks](assets/swagger-overview-get-tasks.png)

### `GET /health` — `200 OK`
![Swagger GET /health 200 response](assets/swagger-health-response-200.png)

### `POST /tasks` — Request & `201 Created`
![Swagger POST /tasks request](assets/swagger-post-tasks-request.png)
![Swagger POST /tasks 201 response](assets/swagger-post-tasks-response-201.png)

### `PUT /tasks/{task_id}` — Request & `200 OK`
![Swagger PUT /tasks/2 request](assets/swagger-put-task-request.png)
![Swagger PUT /tasks/2 200 response](assets/swagger-put-task-response-200.png)

### `DELETE /tasks/{task_id}` — Delete Task
![Swagger DELETE /tasks/2 request](assets/swagger-delete-task-request.png)

### `GET /tasks/{task_id}` — Deleted Task Returns `404 Not Found`
![Swagger GET /tasks/2 request](assets/swagger-get-task-request.png)
![Swagger GET /tasks/2 404 response](assets/swagger-get-task-response-404.png)
