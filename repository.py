
from pathlib import Path

from database import get_db


class TaskRepository:

    def initialize(self):
        """Create the table and seed initial tasks if it is empty."""

        schema_path = Path(__file__).resolve().parent / "schema.sql"
        schema = schema_path.read_text(encoding="utf-8")

        with get_db() as conn:
            conn.execute(schema)

            count = conn.execute(
                "SELECT COUNT(*) AS count FROM tasks"
            ).fetchone()["count"]

            if count == 0:
                conn.cursor().executemany("""
                    INSERT INTO tasks (title, done)
                    VALUES (%s, %s)
                """, [
                    ("Learn FASTAPI", False),
                    ("Build CRUD API", False),
                    ("Learn Git", True)
                ])

    def get_all(self):
        """Retrieve all tasks."""

        with get_db() as conn:
            rows = conn.execute("""
                SELECT id, title, done, created_at, updated_at
                FROM tasks
                ORDER BY id
            """).fetchall()

        return rows

    def get_by_id(self, task_id):
        """Retrieve a task using its ID."""

        with get_db() as conn:
            row = conn.execute("""
                SELECT id, title, done, created_at, updated_at
                FROM tasks
                WHERE id = %s
            """, (task_id,)).fetchone()

        return row

    def create(self, title):
        """Create a new task."""

        with get_db() as conn:
            row = conn.execute("""
                INSERT INTO tasks (title, done)
                VALUES (%s, %s)
                RETURNING id, title, done, created_at, updated_at
            """, (title, False)).fetchone()

        return row

    def update(self, task_id, title, done):
        """Update an existing task."""

        with get_db() as conn:
            row = conn.execute("""
                UPDATE tasks
                SET title = %s,
                    done = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING id, title, done, created_at, updated_at
            """, (title, done, task_id)).fetchone()

        return row

    def delete(self, task_id):
        """Delete a task using its ID."""

        with get_db() as conn:
            cursor = conn.execute("""
                DELETE FROM tasks
                WHERE id = %s
            """, (task_id,))

        return cursor.rowcount > 0

    def reset(self):
        """Delete all tasks and restore the initial seed data."""

        with get_db() as conn:
            conn.execute("TRUNCATE TABLE tasks RESTART IDENTITY")

            conn.cursor().executemany("""
                INSERT INTO tasks (title, done)
                VALUES (%s, %s)
            """, [
                ("Learn FASTAPI", False),
                ("Build CRUD API", False),
                ("Learn Git", True)
            ])
