from models.task import Task,TaskList
from models.goal import Goal,GoalBoard
from storage import load_tasks,save_tasks,load_goals,save_goals


def generate_task_id(counter:int)->str:
    return f"T-{counter:03d}"

def generate_goal_id(counter:int)->str:
    return f"G={counter:03d}"

def save_all(
        task_list:TaskList,
        next_task_num:int,
        goal_board:GoalBoard,
        next_goal_num:int,
)->None:
    save_tasks(task_list,next_task_num)
    save_goals(goal_board,next_goal_num)
    print("All changes saved to data/tasks.json and data/goals.json.")

def display_tasks(task_list:TaskList)->None:
    tasks = task_list.to_list()
    if not tasks:
        print("\nNo Tasks found.")
        return

    print("\n---TASKS---")
    for position,task in enumerate(tasks,start=1):
        desc = f" - {task.description}" if task.description else ""
        print(f"{position}. [{task.task_id}] {task.title}{desc} ({task.status})")

def handle_add_task(task_list:TaskList,next_task_num:int)->tuple[int,bool]:
    title = input("Task title: ").strip()
    if not title:
        print("Task title cannot be empty.")
        return next_task_num,False
    description = input("Description (optional): ").strip()
    task_id = generate_task_id(next_task_num)
    task = Task(task_id=task_id,title=title,description=description,)
    task_list.append(task)
    print(f"Added task [{task_id}]: {title}")
    return next_task_num+1,True

def handle_update_task_status(task_list:TaskList)->bool:
    display_tasks(task_list)
    task_id = input("\nEnter Task ID to update (e.g., T-001): ").strip().upper()
    task=task_list.find_by_id(task_id)
    if task is None:
        print(f"Task '{task_id}' not found.")
        return False

    valid = ", ".join(Task.VALID_STATUSES)
    new_status = input(f"New status ({valid}): ").strip().lower()
    try:
        task.update_status(new_status)
    except ValueError as e:
        print(e)
        return False
    print(f"Updated [{task.task_id}] status to '{task.status}'.")
    return True

def handle_delete_task(task_list:TaskList)->bool:
    display_tasks(task_list)
    task_id = input("\nEnter Task ID to delete (e.g.,T-001): ").strip().upper()
    if task_list.delete_by_id(task_id):
        print(f"Deleted task [{task_id}].")
        return True

    print(f"Task '{task_id}' not found.")
    return False

def task_menu(
        task_list: TaskList,
        next_task_num: int,
        goal_board: GoalBoard,
        next_goal_num: int,
        has_unsaved_changes: bool,
)->tuple[int,bool]:
    while True:
        dirty_marker = " *" if has_unsaved_changes else ""
        print("\n=== LifeLedger > Tasks ===")
        print("[1] View all Tasks")
        print("[2] Add a task")
        print("[3] Update task status")
        print("[4] Delete a task")
        print(f"[5] Save changes{dirty_marker}")
        print("[0] Back to main menu")
        choice = input("Choose an option: ").strip()

        match choice:
            case "1":
                display_tasks(task_list)
            case "2":
                next_task_num,changed = handle_add_task(task_list,next_task_num)
                if changed:
                    has_unsaved_changes =True
            case "3":
                if handle_update_task_status(task_list):
                    has_unsaved_changes = True
            case "4":
                if handle_delete_task(task_list):
                    has_unsaved_changes = True
            case "5":
                save_all(task_list,next_task_num,goal_board,next_goal_num)
                has_unsaved_changes = False
            case "0":
                return next_task_num,has_unsaved_changes
            case _:
                print("Invalid optiion. Please choose 0-5.")

def display_goal_lane(goal_board:GoalBoard,lane_name:str)->None:
    goals = goal_board.get_lane(lane_name)
    print(f"\n---{lane_name.capitalize()} Goals ---")
    if not goals:
        print("(none)")
        return
    for position , goal in enumerate(goals,start=1):
        desc = f" - {goals.description}" if goals.description else ""
        if lane_name == "abandoned" and goal.abandoned_reason:
            print(f"{position}. [{goal.goal_id}] {goal.title}{desc} | Reason: {goal.abandoned_reason}")
        else :
            print(f"{position}. [{goal.goal_id}] {goal.title}{desc} ({goal.priority})")

def handle_view_active_goals(goal_board: GoalBoard)->None:
    valid = ", ".join(Goal.VALID_PRIORITIES)
    selection = input(f"Which lane? ({valid}, or all): ").strip().lower()

    if selection == "all":
        for priority in Goal.VALID_PRIORITIES :
            display_goal_lane(goal_board,priority)
    elif selection in Goal.VALID_PRIORITIES:
        display_goal_lane(goal_board,selection)
    else:
        print(f"Invalid lane '{selection}'.")

def handle_add_goal(goal_board:GoalBoard,next_goal_num:int)->tuple[int,bool]:
    title = input("Goal title: ").strip()
    if not title:
        print("Goal title cannot be empty.")
        return next_goal_num,False

    description = input("Description(optional): ").strip()
    valid = ", ".join(Goal.VALID_PRIORITIES)
    priority = input(f"Priority ({valid}) [immutable]: ").strip().lower()

    try: 
        goal_id = generate_goal_id(next_goal_num)
        goal = Goal(
            goal_id = goal_id,
            title=title,
            description=description,
            priority=priority,
        )    
    except ValueError as e:
        print(e)
        return next_goal_num,False

    goal_board.add_goal(goal)
    print(f"Added goal [{goal_id}] to '{priority}' lane: {title}")
    return next_goal_num+1,True

def handle_complete_goal(goal_board:GoalBoard)->bool:
    for priority in Goal.VALID_PRIORITIES:
        display_goal_lane(goal_board,priority)

    goal_id = input("\nEnter Goal ID to mark completed (e.g., G-001): ")
    if goal_board.complete_goal(goal_id):
        print(f"Moved [{goal_id}] to milestones!")
        return True

    print(f"Active goal '{goal_id}' not found.")
    return False

def handle_abandon_goal(goal_board:GoalBoard)->bool:
    for priority in Goal.VALID_PRIORITIES:
        display_goal_lane(goal_board,priority)

    goal_id = input("\nEnter Goal ID to abandon (e.g., G-001): ")
    reason = input("Reason for abandoning: ").strip()
    if not reason:
        print("Please provide a short reason so you have context later.")
        return False
    if goal_board.abandon_goal(goal_id,reason):
        print(f"Moved [{goal_id}] to abandoned goals.")
        return True
    print(f"Active goal '{goal_id}' not found.")
    return False

def goals_menu(
        goal_board: GoalBoard,
        next_goal_num: int,
        task_list: TaskList,
        next_task_num: int,
        has_unsaved_changes: bool,
)-> tuple[int,bool]:
    while True:
        dirty_marker = " *"if has_unsaved_changes else ""
        print("\n=== LifeLedger > Goals ===")
        print("[1] View active goals (by lane)")
        print("[2] View milestones (completed)")
        print("[3] View abandoned goals")
        print("[4] Add a goal")
        print("[5] Mark goal as completed (-> milestones)")
        print("[6] Abandon a goal (with reason -> abandoned)")
        print(f"[7] Save changes{dirty_marker}")
        print("[0] Back to main menu")

        choice = input("Choose an Option: ").strip()
        match choice:
            case "1":
                handle_view_active_goals(goal_board)
            case "2":
                display_goal_lane(goal_board, "milestones")
            case "3":
                display_goal_lane(goal_board,"abandoned")
            case "4":
                next_goal_num, changed = handle_add_goal(goal_board,next_goal_num)
                if changed:
                    has_unsaved_changes = True
            case "5":
                if handle_complete_goal(goal_board):
                    has_unsaved_changes = True
            case "6":
                if handle_abandon_goal(goal_board):
                    has_unsaved_changes = True
            case "7":
                save_all(task_list,next_task_num,goal_board,next_goal_num)
                has_unsaved_changes = False
            case "0":
                return next_goal_num,has_unsaved_changes
            case _:
                print("Invalid option. Please choose 0-7.")

def main()->None:
    task_list,next_task_num=load_tasks()
    goal_board,next_goal_num=load_goals()
    has_unsaved_changes=False

    while True:
        dirty_marker = " *" if has_unsaved_changes else ""
        print("\n=== LifeLedger ===")
        print("[1] Tasks")
        print("[2] Goals")
        print(f"[3] Save changes{dirty_marker}")
        print("[0] Exit")

        choice = input("Choose an option: ").strip()

        match choice:
            case "1":
                next_task_num, has_unsaved_changes = task_menu(
                    task_list, next_task_num, goal_board, next_goal_num, has_unsaved_changes
                )
            case "2":
                next_goal_num, has_unsaved_changes = goals_menu(
                    goal_board, next_goal_num, task_list, next_task_num, has_unsaved_changes
                )
            case "3":
                save_all(task_list, next_task_num, goal_board, next_goal_num)
                has_unsaved_changes = False
            case "0":
                if has_unsaved_changes:
                    answer = input("You have unsaved changes. Save before exiting? (y/n): ").strip().lower()
                    if answer == "y":
                        save_all(task_list, next_task_num, goal_board, next_goal_num)
                print("Goodbye!")
                break
            case _:
                print("Invalid option. Please choose 0–3.")


if __name__ == "__main__":
    main()