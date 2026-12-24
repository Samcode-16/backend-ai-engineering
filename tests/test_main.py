import pytest
from fastapi.testclient import TestClient

import todo_api.main as todo_main


@pytest.fixture(autouse=True)
def reset_store() -> None:
    """Reset the in-memory store before every test so tests stay isolated."""
    todo_main.tasks_db.clear()
    todo_main.next_id = 1


client = TestClient(todo_main.app)


# ---------------------------------------------------------------------------
# Health & Swagger UI
# ---------------------------------------------------------------------------
def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_swagger_ui_and_openapi_available() -> None:
    docs_response = client.get("/docs")
    assert docs_response.status_code == 200

    openapi_response = client.get("/openapi.json")
    assert openapi_response.status_code == 200
    paths = openapi_response.json()["paths"]
    assert "/health" in paths
    assert "/tasks" in paths
    assert "/tasks/{task_id}" in paths


# ---------------------------------------------------------------------------
# POST /tasks
# ---------------------------------------------------------------------------
def test_create_task_default_done_false() -> None:
    response = client.post("/tasks", json={"title": "  Learn FastAPI  "})
    assert response.status_code == 201
    assert response.json() == {"id": 1, "title": "Learn FastAPI", "done": False}


def test_create_task_with_done_true() -> None:
    response = client.post("/tasks", json={"title": "Setup uv", "done": True})
    assert response.status_code == 201
    assert response.json() == {"id": 1, "title": "Setup uv", "done": True}


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"done": True},
        {"title": ""},
        {"title": "   "},
        {"title": "Valid", "done": "not-a-bool"},
    ],
)
def test_create_task_validation_errors(payload: dict) -> None:
    response = client.post("/tasks", json=payload)
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# GET /tasks and GET /tasks/{task_id}
# ---------------------------------------------------------------------------
def test_get_all_tasks_empty_then_populated() -> None:
    empty_response = client.get("/tasks")
    assert empty_response.status_code == 200
    assert empty_response.json() == []

    client.post("/tasks", json={"title": "Task 1"})
    client.post("/tasks", json={"title": "Task 2", "done": True})

    list_response = client.get("/tasks")
    assert list_response.status_code == 200
    assert list_response.json() == [
        {"id": 1, "title": "Task 1", "done": False},
        {"id": 2, "title": "Task 2", "done": True},
    ]


def test_get_single_task_success() -> None:
    client.post("/tasks", json={"title": "Read docs"})
    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json() == {"id": 1, "title": "Read docs", "done": False}


def test_get_single_task_not_found() -> None:
    response = client.get("/tasks/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id 99 not found."}


@pytest.mark.parametrize("bad_id", ["0", "-1", "abc"])
def test_get_single_task_invalid_id(bad_id: str) -> None:
    response = client.get(f"/tasks/{bad_id}")
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# PUT /tasks/{task_id}
# ---------------------------------------------------------------------------
def test_put_task_replaces_both_fields() -> None:
    client.post("/tasks", json={"title": "Old title", "done": False})

    response = client.put("/tasks/1", json={"title": "  New title  ", "done": True})
    assert response.status_code == 200
    assert response.json() == {"id": 1, "title": "New title", "done": True}


def test_put_task_not_found() -> None:
    response = client.put("/tasks/42", json={"title": "New", "done": True})
    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id 42 not found."}


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": "Only title"},
        {"done": True},
        {"title": "   ", "done": True},
        {"title": "Valid", "done": "invalid"},
    ],
)
def test_put_task_validation_errors(payload: dict) -> None:
    client.post("/tasks", json={"title": "Original", "done": False})
    response = client.put("/tasks/1", json=payload)
    assert response.status_code == 422


@pytest.mark.parametrize("bad_id", ["0", "-5", "xyz"])
def test_put_task_invalid_id(bad_id: str) -> None:
    response = client.put(f"/tasks/{bad_id}", json={"title": "Valid", "done": True})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# PATCH /tasks/{task_id}
# ---------------------------------------------------------------------------
def test_patch_task_title_only() -> None:
    client.post("/tasks", json={"title": "Draft", "done": True})

    response = client.patch("/tasks/1", json={"title": "  Published  "})
    assert response.status_code == 200
    assert response.json() == {"id": 1, "title": "Published", "done": True}


def test_patch_task_done_true_only() -> None:
    client.post("/tasks", json={"title": "Walk dog", "done": False})

    response = client.patch("/tasks/1", json={"done": True})
    assert response.status_code == 200
    assert response.json() == {"id": 1, "title": "Walk dog", "done": True}


def test_patch_task_done_false_only() -> None:
    client.post("/tasks", json={"title": "Walk dog", "done": True})

    response = client.patch("/tasks/1", json={"done": False})
    assert response.status_code == 200
    assert response.json() == {"id": 1, "title": "Walk dog", "done": False}


def test_patch_task_both_fields() -> None:
    client.post("/tasks", json={"title": "Old", "done": False})

    response = client.patch("/tasks/1", json={"title": "Updated", "done": True})
    assert response.status_code == 200
    assert response.json() == {"id": 1, "title": "Updated", "done": True}


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": None, "done": None},
    ],
)
def test_patch_task_both_empty_returns_400(payload: dict) -> None:
    client.post("/tasks", json={"title": "Keep me", "done": False})

    response = client.patch("/tasks/1", json=payload)
    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "At least one of 'title' or 'done' must be provided to update a task."
    )


def test_patch_task_not_found() -> None:
    response = client.patch("/tasks/7", json={"done": True})
    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id 7 not found."}


@pytest.mark.parametrize(
    "payload",
    [
        {"title": ""},
        {"title": "   "},
        {"title": "", "done": None},
        {"done": "maybe"},
    ],
)
def test_patch_task_validation_errors(payload: dict) -> None:
    client.post("/tasks", json={"title": "Keep me", "done": False})
    response = client.patch("/tasks/1", json=payload)
    assert response.status_code == 422


@pytest.mark.parametrize("bad_id", ["0", "-2", "nope"])
def test_patch_task_invalid_id(bad_id: str) -> None:
    response = client.patch(f"/tasks/{bad_id}", json={"done": True})
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# DELETE /tasks/{task_id}
# ---------------------------------------------------------------------------
def test_delete_task_success_and_verify_gone() -> None:
    client.post("/tasks", json={"title": "Delete me"})

    delete_response = client.delete("/tasks/1")
    assert delete_response.status_code == 204
    assert delete_response.text == ""

    get_response = client.get("/tasks/1")
    assert get_response.status_code == 404


def test_delete_task_not_found() -> None:
    response = client.delete("/tasks/123")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id 123 not found."}


@pytest.mark.parametrize("bad_id", ["0", "-1", "abc"])
def test_delete_task_invalid_id(bad_id: str) -> None:
    response = client.delete(f"/tasks/{bad_id}")
    assert response.status_code == 422
