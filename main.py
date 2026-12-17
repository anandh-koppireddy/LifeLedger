from models.task import Task,TaskList
from storage import load_tasks,save_tasks


def generate_task_id(counter:int)->str:
    return f"T-{counter:03d}"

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

def handle_update_status(task_list:TaskList)->bool:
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

def main()->None:
    task_list,next_task_num=load_tasks()
    has_unsaved_changes=False

    while True:
        dirty_marker = " *"if has_unsaved_changes else ""
        print("\n=== LifeLedger (Tasks) ===")
        print("[1] View all tasks")
        print("[2] Add a task")
        print("[3] Update task status")
        print("[4] Delete a task")
        print(f"[5] Save changes{dirty_marker}")
        print("[0] Exit")

        choice = input("Choose an option: ").strip()
        match choice:
            case "1":
                display_tasks(task_list)
            case "2":
                next_task_num,changed=handle_add_task(task_list,next_task_num)
                if changed:
                    has_unsaved_changes = True
            case "3":
                if handle_update_status(task_list):
                    has_unsaved_changes = True
            case "4":
                if handle_delete_task(task_list):
                    has_unsaved_changes = True
            case "5":
                save_tasks(task_list,next_task_num)
                has_unsaved_changes=False
                print("All changes saved.")
            case "0":
                if has_unsaved_changes:
                    answer = input("You have unsaved changes. Save before exiting? (y/n): ").strip().lower()
                    if answer == "y":
                        save_tasks(task_list,next_task_num)
                        print("Changes Saved.")
                print("Goodbye!")
                break
            case _:
                print("Invalid option. Please choose 0-5")

if __name__ == "__main__":
    main()
