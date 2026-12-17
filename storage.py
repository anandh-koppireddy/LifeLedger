import json
from pathlib import Path

from models.task import Task, TaskList
from models.goal import Goal, GoalBoard

DATA_DIR = Path("data")
TASKS_FILE = DATA_DIR/"tasks.json"
GOALS_FILE =  DATA_DIR/"goals.json"

def load_tasks(filepath:Path = TASKS_FILE)->tuple[TaskList,int]:
    """Load Tasks and the next ID counter from JSON.
    Returns an empty Tasklist and counter=1 if the file doesn't exist or cannot be parsed.
    """
    task_list = TaskList()

    if not filepath.exists():
        return task_list,1

    try:
        with open(filepath,"r",encoding="utf-8") as f:
            data=json.load(f)
    except(json.JSONDecodeError,OSError):
        return task_list,1

    for item in data.get("tasks",[]):
        task_list.append(Task.from_dict(item))

    next_task_num = data.get("next_task_num",1)
    return task_list,next_task_num

def save_tasks(
        task_list:TaskList,
        next_task_num:int,
        filepath:Path=TASKS_FILE,
)->None:
    """Write the TaskList and next ID counter to JSON."""
    filepath.parent.mkdir(parents=True,exist_ok=True)

    payload = {
        "next_task_num":next_task_num,
        "tasks":[task.to_dict() for task in task_list.to_list()],
    }

    with open(filepath,"w",encoding="utf-8")as f:
        json.dump(payload,f,indent=2)

def load_goals(filepath: Path = GOALS_FILE)-> tuple[GoalBoard,int]:
    board = GoalBoard()

    if not filepath.exists():
        return board,1

    try:
        with open(filepath,"r",encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError,OSError):
        return board,1

    for item in data.get("goals",[]):
        board.add_goal(Goal.from_dict(item))

    next_goal_num = data.get("next_goal_num",1)
    return board, next_goal_num

def save_goals(
        board:GoalBoard,
        next_goal_num:int,
        filepath: Path = GOALS_FILE,
)->None:
    filepath.parent.mkdir(parents=True,exist_ok=True)
    payload = {
        "next_goal_num":next_goal_num,
        "goals":[goal.to_dict() for goal in board.to_list()],
    }

    with open(filepath,"w",encoding="utf-8") as f:
        json.dump(payload,f,indent=2)