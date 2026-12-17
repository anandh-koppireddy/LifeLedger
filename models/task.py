from datetime import datetime


class Task:
    VALID_STATUSES = ("pending","ongoing","completed")

    def __init__(
            self,
            task_id:str,
            title:str,
            description:str="",
            status:str="pending",
            created_at:str|None=None,
    ):
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{status}'. Must be one from {self.VALID_STATUSES}.")

        self.task_id = task_id
        self.title = title
        self.description = description
        self.status=status
        self.created_at = created_at or datetime.now().isoformat(timespec="seconds")

    def update_status(self,new_status:str)->None:
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{new_status}'. Must be one from {self.VALID_STATUSES}.")
        self.status = new_status

    def to_dict(self)->dict:
        """Convert this Task object into a JSON-serializable dictionary."""
        return {
            "task_id":self.task_id,
            "title":self.title,
            "description":self.description,
            "status":self.status,
            "created_at":self.created_at,
        }

    @classmethod
    def from_dict(cls,data:dict)->"Task":
        """"Reconstruct a Task object from a dictionary loaded from JSON"""
        return cls(
            task_id=data["task_id"],
            title=data["title"],
            description=data.get("description",""),
            status=data.get("status","pending"),
            created_at=data.get("created_at")
        )

    def __repr__(self)->str:
        return f"Task(id={self.task_id!r},title={self.title!r},status={self.status!r})"


class TaskNode:
    def __init__(self,task:Task|None=None):
        self.task=task
        self.next:TaskNode|None=None


class TaskList:
    def __init__(self):
        self.head=TaskNode(None)

    def append(self,task:Task)->None:
        curr=self.head
        while curr.next is not None:
            curr = curr.next
        curr.next = TaskNode(task)

    def find_by_id(self,task_id:str)->Task|None:
        curr = self.head.next
        while curr is not None:
            if curr.task is not None and curr.task.task_id == task_id:
                return curr.task
            curr=curr.next
        return None

    def delete_by_id(self,task_id:str)->bool:
        prev = self.head
        curr=self.head.next
        while curr is not None:
            if curr.task is not None and curr.task.task_id == task_id:
                prev.next=curr.next
                return True
            prev = curr
            curr = curr.next
        return False

    def to_list(self) -> list[Task]:
        tasks:list[Task]=[]
        curr=self.head.next
        while curr is not None:
            if curr.task is not None:
                tasks.append(curr.task)
            curr = curr.next
        return tasks
