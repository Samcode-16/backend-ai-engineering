
from repository import TaskRepository


class TaskNotFoundError(Exception):
    pass


class TaskService:

    def __init__(self, repository: TaskRepository):
        self.repository = repository

    def get_all_tasks(self):
        return self.repository.get_all()

    def get_task(self, task_id: int):
        task = self.repository.get_by_id(task_id)

        if task is None:
            raise TaskNotFoundError("Task not found")

        return task

    def create_task(self, title: str | None):
        if title is None or not title.strip():
            raise ValueError("Task title is required")

        return self.repository.create(title.strip())

    def update_task(
        self,
        task_id: int,
        title: str | None,
        done: bool | None
    ):
        # First check whether the task exists.
        existing_task = self.repository.get_by_id(task_id)

        if existing_task is None:
            raise TaskNotFoundError("Task not found")

        # At least one field must be supplied.
        if title is None and done is None:
            raise ValueError(
                "At least one field (title or done) must be provided for update"
            )

        # A supplied title cannot be empty.
        if title is not None and not title.strip():
            raise ValueError("Task title cannot be empty")

        new_title = (
            title.strip() if title is not None
            else existing_task["title"]
        )

        new_done = (
            done if done is not None
            else existing_task["done"]
        )

        return self.repository.update(
            task_id,
            new_title,
            new_done
        )

    def delete_task(self, task_id: int):
        deleted = self.repository.delete(task_id)

        if not deleted:
            raise TaskNotFoundError("Task not found")

    def reset_tasks(self):
        self.repository.reset()
