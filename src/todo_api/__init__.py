import uvicorn

from todo_api.main import app


def run() -> None:
    """Start the FastAPI server with auto-reload for local development."""
    uvicorn.run("todo_api.main:app", host="127.0.0.1", port=8000, reload=True)


__all__ = ["app", "run"]
