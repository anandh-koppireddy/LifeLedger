import unittest
from models.task import Task,TaskList

class TestTask(unittest.TestCase):
    def test_valid_status_update(self):
        task = Task(task_id="T-001", title="Study DSA")
        task.update_status("completed")
        self.assertEqual(task.status, "completed")

    def test_invalid_status_raises_value_error(self):
        with self.assertRaises(ValueError):
            Task(task_id="T-001", title="Study DSA", status="done")

        task = Task(task_id="T-002", title="Write tests")
        with self.assertRaises(ValueError):
            task.update_status("invalid")

    def test_serialization_round_trip(self):
        original = Task(
            task_id="T-003",
            title="Read paper",
            description="Notes for Track A",
            status="ongoing",
            created_at="2026-12-17T10:00:00",
        )
        restored = Task.from_dict(original.to_dict())

        self.assertEqual(restored.task_id, original.task_id)
        self.assertEqual(restored.title, original.title)
        self.assertEqual(restored.description, original.description)
        self.assertEqual(restored.status, original.status)
        self.assertEqual(restored.created_at, original.created_at)


class TestTaskList(unittest.TestCase):
    def setUp(self):
        """Runs automatically before every test method in this class."""
        self.task_list = TaskList()
        self.task_list.append(Task(task_id="T-001", title="Task 1"))
        self.task_list.append(Task(task_id="T-002", title="Task 2"))
        self.task_list.append(Task(task_id="T-003", title="Task 3"))

    def test_delete_head_node(self):
        deleted = self.task_list.delete_by_id("T-001")
        remaining_ids = [t.task_id for t in self.task_list.to_list()]

        self.assertTrue(deleted)
        self.assertEqual(remaining_ids, ["T-002", "T-003"])

    def test_delete_middle_node(self):
        deleted = self.task_list.delete_by_id("T-002")
        remaining_ids = [t.task_id for t in self.task_list.to_list()]

        self.assertTrue(deleted)
        self.assertEqual(remaining_ids, ["T-001", "T-003"])

    def test_delete_nonexistent_id(self):
        deleted = self.task_list.delete_by_id("T-999")
        remaining_ids = [t.task_id for t in self.task_list.to_list()]

        self.assertFalse(deleted)
        self.assertEqual(remaining_ids, ["T-001", "T-002", "T-003"])


if __name__ == "__main__":
    unittest.main()