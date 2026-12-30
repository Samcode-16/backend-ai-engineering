# Task API (CRUD Assignment)

A lightweight REST API built with **FastAPI** for managing a list of tasks with full CRUD operations (`GET`, `POST`, `PUT`, `DELETE`). Tasks are persisted in a local **SQLite** database (`tasks.db`) that is automatically created and seeded with 3 sample tasks on startup, with input validation and proper HTTP status codes (`200`, `201`, `204`, `400`, `404`).

## Install & Run (How to Start the Project)

Requires [uv](https://docs.astral.sh/uv/) (Python `>=3.13`). SQLite is built into Python's standard library (`sqlite3`), so no separate database server or manual setup is needed.

```bash
git clone https://github.com/Samcode-16/backend-ai-engineering.git
cd backend-ai-engineering
uv run fastapi dev main.py
```

On startup, `initialize_database()` in `main.py` automatically creates `tasks.db` (if it does not exist), creates the `tasks` table, and seeds the 3 sample tasks when the table is empty.

- API base URL: `http://127.0.0.1:8000`
- Interactive Swagger UI: `http://127.0.0.1:8000/docs`

## Database (SQLite)

### Why SQLite was chosen

- **Zero setup:** Built directly into Python via the standard library `sqlite3` module—no separate database service to install or configure.
- **Persistence across restarts:** Unlike the original in-memory Python list, tasks are written to disk so they survive server restarts.
- **Portable & lightweight:** Stores the entire database in a single local file, which fits a small single-service CRUD API well.
- **Real SQL & constraints:** Supports standard SQL queries (`SELECT`, `INSERT`, `UPDATE`, `DELETE`), primary keys, `NOT NULL`, `DEFAULT`, and `CHECK` constraints (`done IN (0, 1)`).

### Where the database file is stored

The database file is stored at `tasks.db` in the project root directory (next to `main.py`):

```python
DB_PATH = Path(__file__).resolve().parent / "tasks.db"
```

Because `*.db`, `*.db-shm`, and `*.db-wal` are listed in `.gitignore`, the database file is not tracked in Git. Anyone who clones the repository gets a fresh `tasks.db` created automatically when starting the API.

### Schema

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
        CHECK(done IN (0, 1))
)
```

### Database Viewer Screenshot

Opened `tasks.db` in **DB Browser for SQLite** (`v3.13.1`):

![DB Browser for SQLite viewing tasks.db](assets/sqlite-viewer.png)

> **Note:** Save your screenshot from DB Browser for SQLite as `assets/sqlite-viewer.png` so the image above renders on GitHub.

### Example SQL Query Executed

Query run against a freshly initialized `tasks.db`:

```sql
SELECT id, title, done FROM tasks ORDER BY id;
```

Output:

| id | title | done |
| --- | --- | --- |
| 1 | Learn FASTAPI | 0 |
| 2 | Build CRUD API | 0 |
| 3 | Learn Git | 1 |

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

## Mortality Experiment (Before SQLite)

Previously, after creating two new tasks (`id: 4` and `id: 5`), restarting the server and calling `GET /tasks` returned only the original 3 seeded tasks—the newly created tasks disappeared. This happened because `tasks` was stored in a plain Python list in RAM, which is wiped when the server process stops and re-initialized from scratch on startup. This motivated migrating the CRUD endpoints to **SQLite** (`tasks.db`).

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

## AI vs Me

The `CRUD_AI_assignment` folder contains the AI version, and this folder
(`CRUD_assignment`) contains my implementation. Both provide an in-memory
FastAPI task API, but they make different design choices:

| Area | AI version (`CRUD_AI_assignment`) | My version (`CRUD_assignment`) |
|---|---|---|
| Initial task data | Starts with an empty task list. | Starts with three sample tasks. |
| API information | Provides `/health`; no root metadata or reset route. | Provides `/` with API metadata, `/health`, and `/reset` to restore the sample tasks. |
| Updating a task | Uses `PUT` to replace both required fields and `PATCH` for partial updates. | Uses `PUT` for partial updates; there is no separate `PATCH` route. |
| Input and ID validation | Trims titles, rejects blank titles, and requires positive task IDs. Validation failures generally return `422`; an empty `PATCH` returns `400`. | Trims and rejects blank titles on create/update. Missing or blank create/update data returns `400`; invalid integer path values are handled by FastAPI, while non-positive IDs do not match a task and return `404`. |
| Error response shape | Uses FastAPI-style `{"detail": ...}` errors. | Uses `{"error": ...}` for application-level not-found and bad-request errors. |
| Automated tests | Includes a pytest suite covering endpoints, validation, and status codes. | The assignment folder has no corresponding test suite; the README documents the manual Swagger and `curl` checks. |
| Implementation style | Route handlers are functions, with class-based Pydantic models for request and response schemas. | Route handlers are functions; the request schemas are also defined with Pydantic model classes. |

### What I built and demonstrated

- Implemented the API in a single `main.py`, including seeded sample tasks and a
  reset endpoint.
- Chose partial-update behavior for `PUT` rather than splitting full replacement
  and partial update across `PUT` and `PATCH`.
- Tested the API interactively in Swagger UI and documented request/response
  screenshots, a Windows PowerShell `curl.exe` example, and what happens to
  in-memory tasks after restarting the server.

These are differences in implementation and API behavior, not a claim that one
version is universally better. The AI version includes a separate `PATCH`
endpoint and automated tests; my version demonstrates seeded data, reset
behavior, and manual API testing.

## Assignment Reflection

### My prompt to the AI

> You are a beginner at backend engineering, create a basic to do list CRUD API using FAST API and uv using python. I want you to create operations like get, get health, update, put, post, delete and get particular task. I need validation for each code status for endpoints. You will use in memory storage and swagger ui for testing from ui. The task must consist of a title and done keywords(true or false for sone). It should allow editing the task title as well as done with validation like one of them should be filled atleast to update, and if both empty it should send error message.

### What the AI did better

The AI version is more structured: it separates create, full-replacement, and
partial-update schemas, documents the endpoints and status codes, and includes
automated tests for successful requests and validation errors. I understand how
its implementation works: FastAPI calls the route functions, Pydantic model
classes validate request data, and an in-memory dictionary stores tasks. The
route handlers themselves are function-based in both versions; the AI version
uses more schema classes rather than class-based route handlers.

### What the AI got wrong or interpreted differently

- The prompt asks for an update where at least one of `title` or `done` is
  provided. The AI implements that behavior with `PATCH`, but makes `PUT`
  require both fields. My version puts the partial-update behavior on `PUT`
  instead. The prompt did not specify which HTTP method should perform partial
  updates, so this is an interpretation rather than a clear omission.
- The AI returns `422` for a missing or blank title on task creation, while my
  version returns `400`. The prompt asked for status-code validation but did not
  prescribe the exact code for this error.
- The AI starts with an empty task list. My version seeds three example tasks.
  The prompt did not say whether tasks should be seeded.

### What my prompt left unspecified

My prompt did not define whether task data should start empty or with examples,
whether `PUT` should replace all fields or allow a partial update, or which
specific status code and error-response format to use for invalid input. It
also did not ask for automated tests, a root metadata endpoint, or a reset
endpoint. The AI chose an empty initial store, strict full-replacement `PUT`
with partial updates on `PATCH`, FastAPI-style `422` validation errors, and a
test suite. My implementation instead uses three seeded tasks, partial updates
with `PUT`, `400` for missing or blank create/update data, and adds `/` and
`/reset`.
