"""A small command-line to-do list with JSON file storage."""

import json
import os
import sys
import tempfile
from datetime import date
from pathlib import Path


class TaskList:
    """Manage tasks stored in a JSON file."""

    def __init__(self, storage_path: Path | str | None = None) -> None:
        self.storage_path = (
            Path(storage_path)
            if storage_path is not None
            else Path(__file__).with_name("tasks.json")
        )
        self.tasks = self._load()

    def _load(self) -> list[dict[str, object]]:
        if not self.storage_path.exists():
            return []

        try:
            tasks = json.loads(self.storage_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise ValueError(f"Could not read tasks from {self.storage_path}: {error}") from error

        if not isinstance(tasks, list) or any(
            not isinstance(task, dict)
            or not isinstance(task.get("id"), int)
            or not isinstance(task.get("description"), str)
            or not isinstance(task.get("due_date"), str)
            or not isinstance(task.get("completed"), bool)
            for task in tasks
        ):
            raise ValueError(f"Invalid task data in {self.storage_path}.")
        return tasks

    def _save(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        file_descriptor, temporary_path = tempfile.mkstemp(
            dir=self.storage_path.parent,
            prefix=f".{self.storage_path.name}.",
            suffix=".tmp",
        )
        try:
            with os.fdopen(file_descriptor, "w", encoding="utf-8") as temporary_file:
                json.dump(self.tasks, temporary_file, indent=2)
                temporary_file.write("\n")
            os.replace(temporary_path, self.storage_path)
        finally:
            if os.path.exists(temporary_path):
                os.unlink(temporary_path)

    def add(self, description: str, due_date: str | None = None) -> dict[str, object]:
        description = description.strip()
        if not description:
            raise ValueError("Task description cannot be empty.")

        task_date = date.today().isoformat() if due_date is None else due_date
        try:
            parsed_date = date.fromisoformat(task_date)
        except ValueError as error:
            raise ValueError("Due date must use YYYY-MM-DD format.") from error
        if parsed_date.isoformat() != task_date:
            raise ValueError("Due date must use YYYY-MM-DD format.")

        task: dict[str, object] = {
            "id": max((int(item["id"]) for item in self.tasks), default=0) + 1,
            "description": description,
            "due_date": task_date,
            "completed": False,
        }
        self.tasks.append(task)
        self._save()
        return task

    def complete(self, task_id: int) -> bool:
        task = self._find(task_id)
        if task is None or task["completed"]:
            return False
        task["completed"] = True
        self._save()
        return True

    def delete(self, task_id: int) -> bool:
        task = self._find(task_id)
        if task is None:
            return False
        self.tasks.remove(task)
        self._save()
        return True

    def _find(self, task_id: int) -> dict[str, object] | None:
        return next((task for task in self.tasks if task["id"] == task_id), None)


def show_tasks(task_list: TaskList) -> None:
    if not task_list.tasks:
        print("\nYour to-do list is empty.")
        return

    print("\nYour tasks:")
    for task in task_list.tasks:
        status = "Done" if task["completed"] else "Pending"
        print(f'  {task["id"]}. [{status}] {task["description"]} (due {task["due_date"]})')


def main() -> int:
    try:
        task_list = TaskList()
        print("To-Do List")
        while True:
            print("\n1. View tasks\n2. Add task\n3. Complete task\n4. Delete task\n5. Quit")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                show_tasks(task_list)
            elif choice == "2":
                description = input("Task description: ")
                due_date = input("Due date (YYYY-MM-DD, blank for today): ").strip()
                try:
                    task = task_list.add(description, due_date or None)
                except ValueError as error:
                    print(error)
                    continue
                print(f'Added task {task["id"]}.')
            elif choice in {"3", "4"}:
                try:
                    task_id = int(input("Task number: ").strip())
                except ValueError:
                    print("Please enter a valid task number.")
                    continue

                changed = (
                    task_list.complete(task_id)
                    if choice == "3"
                    else task_list.delete(task_id)
                )
                if changed:
                    print("Task completed." if choice == "3" else "Task deleted.")
                else:
                    print("Task not found." if choice == "4" else "Task not found or already completed.")
            elif choice == "5":
                print("Goodbye!")
                return 0
            else:
                print("Please choose an option from 1 to 5.")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
