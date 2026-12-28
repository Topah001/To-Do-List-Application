"""Tests for the command-line to-do list."""

import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from todo import TaskList, main


class TaskListTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.storage_path = Path(self.temp_directory.name) / "tasks.json"
        self.task_list = TaskList(self.storage_path)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_add_defaults_due_date_to_today_and_persists(self) -> None:
        task = self.task_list.add("  Buy groceries  ")

        self.assertEqual(task["description"], "Buy groceries")
        self.assertEqual(task["due_date"], date.today().isoformat())
        self.assertFalse(task["completed"])
        self.assertEqual(TaskList(self.storage_path).tasks, [task])

    def test_add_accepts_a_specific_due_date(self) -> None:
        task = self.task_list.add("Pay rent", "2026-11-01")

        self.assertEqual(task["due_date"], "2026-11-01")

    def test_add_rejects_empty_description_or_invalid_date(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            self.task_list.add("  ")
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            self.task_list.add("Pay rent", "not-a-date")

    def test_complete_and_delete_tasks(self) -> None:
        task = self.task_list.add("Write report")
        task_id = int(task["id"])

        self.assertTrue(self.task_list.complete(task_id))
        self.assertFalse(self.task_list.complete(task_id))
        self.assertTrue(TaskList(self.storage_path).tasks[0]["completed"])
        self.assertTrue(self.task_list.delete(task_id))
        self.assertFalse(self.task_list.delete(task_id))
        self.assertEqual(TaskList(self.storage_path).tasks, [])

    def test_menu_continues_after_an_invalid_due_date(self) -> None:
        answers = ["2", "Pay rent", "tomorrow", "2", "Pay rent", "2026-11-01", "5"]
        with patch("todo.TaskList", return_value=self.task_list), \
                patch("builtins.input", side_effect=answers), patch("builtins.print"):
            self.assertEqual(main(), 0)
        self.assertEqual([task["due_date"] for task in self.task_list.tasks], ["2026-11-01"])


if __name__ == "__main__":
    unittest.main()
