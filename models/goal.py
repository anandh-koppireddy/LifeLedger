from datetime import datetime


class Goal:
    VALID_STATUSES = ("ongoing", "completed", "abandoned")
    VALID_PRIORITIES = ("casual", "moderate", "ultimatum")

    def __init__(
        self,
        goal_id: str,
        title: str,
        description: str = "",
        priority: str = "casual",
        status: str = "ongoing",
        created_at: str | None = None,
        abandoned_reason: str = "",
    ):
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{status}'. Must be one of {self.VALID_STATUSES}.")
        if priority not in self.VALID_PRIORITIES:
            raise ValueError(f"Invalid priority '{priority}'. Must be one of {self.VALID_PRIORITIES}.")

        self.goal_id = goal_id
        self.title = title
        self.description = description
        self.priority = priority
        self.status = status
        self.created_at = created_at or datetime.now().isoformat(timespec="seconds")
        self.abandoned_reason = abandoned_reason

    def update_status(self, new_status: str) -> None:
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{new_status}'. Must be one of {self.VALID_STATUSES}.")
        self.status = new_status

    def abandon(self, reason: str) -> None:
        self.status = "abandoned"
        self.abandoned_reason = reason.strip()

    def to_dict(self) -> dict:
        return {
            "goal_id": self.goal_id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at,
            "abandoned_reason": self.abandoned_reason,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Goal":
        return cls(
            goal_id=data["goal_id"],
            title=data["title"],
            description=data.get("description", ""),
            priority=data.get("priority", "casual"),
            status=data.get("status", "ongoing"),
            created_at=data.get("created_at"),
            abandoned_reason=data.get("abandoned_reason", ""),
        )

    def __repr__(self) -> str:
        return (
            f"Goal(id={self.goal_id!r}, title={self.title!r}, "
            f"priority={self.priority!r}, status={self.status!r})"
        )


class GoalNode:
    def __init__(self, goal: Goal | None = None):
        self.goal = goal
        self.next: GoalNode | None = None


class GoalList:
    def __init__(self):
        self.head = GoalNode(None)

    def append_node(self, node: GoalNode) -> None:
        """Attach an existing GoalNode at the end of this list."""
        node.next = None  # Crucial: detach from any previous chain
        curr = self.head
        while curr.next is not None:
            curr = curr.next
        curr.next = node

    def append(self, goal: Goal) -> None:
        self.append_node(GoalNode(goal))

    def find_by_id(self, goal_id: str) -> Goal | None:
        curr = self.head.next
        while curr is not None:
            if curr.goal is not None and curr.goal.goal_id == goal_id:
                return curr.goal
            curr = curr.next
        return None

    def pop_node_by_id(self, goal_id: str) -> GoalNode | None:
        prev = self.head
        curr = self.head.next
        while curr is not None:
            if curr.goal is not None and curr.goal.goal_id == goal_id:
                prev.next = curr.next
                curr.next = None  # Prevent dragging the rest of the old list
                return curr
            prev = curr
            curr = curr.next
        return None

    def to_list(self) -> list[Goal]:
        goals: list[Goal] = []
        curr = self.head.next
        while curr is not None:
            if curr.goal is not None:
                goals.append(curr.goal)
            curr = curr.next
        return goals


class GoalBoard:
    LANE_NAMES = ("casual", "moderate", "ultimatum", "milestones", "abandoned")

    def __init__(self):
        self.lanes: dict[str, GoalList] = {name: GoalList() for name in self.LANE_NAMES}

    def add_goal(self, goal: Goal) -> None:
        if goal.status == "completed":
            self.lanes["milestones"].append(goal)
        elif goal.status == "abandoned":
            self.lanes["abandoned"].append(goal)
        else:
            # Active ("ongoing") goal goes into its immutable priority lane
            self.lanes[goal.priority].append(goal)

    def _pop_from_active(self, goal_id: str) -> GoalNode | None:
        for priority in Goal.VALID_PRIORITIES:
            node = self.lanes[priority].pop_node_by_id(goal_id)
            if node is not None:
                return node
        return None

    def complete_goal(self, goal_id: str) -> bool:
        node = self._pop_from_active(goal_id)
        if node is None or node.goal is None:
            return False

        node.goal.update_status("completed")
        self.lanes["milestones"].append_node(node)
        return True

    def abandon_goal(self, goal_id: str, reason: str) -> bool:
        node = self._pop_from_active(goal_id)
        if node is None or node.goal is None:
            return False

        node.goal.abandon(reason)
        self.lanes["abandoned"].append_node(node)
        return True

    def get_lane(self, lane_name: str) -> list[Goal]:
        if lane_name not in self.lanes:
            raise ValueError(f"Invalid lane '{lane_name}'. Must be one of {self.LANE_NAMES}.")
        return self.lanes[lane_name].to_list()

    def to_list(self) -> list[Goal]:
        all_goals: list[Goal] = []
        for lane in self.lanes.values():
            all_goals.extend(lane.to_list())
        return all_goals