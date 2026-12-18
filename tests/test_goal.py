import unittest

from models.goal import Goal, GoalBoard


class TestGoal(unittest.TestCase):
    def test_invalid_status_or_priority_raises_value_error(self):
        with self.assertRaises(ValueError):
            Goal(goal_id="G-001", title="Test", status="pending")

        with self.assertRaises(ValueError):
            Goal(goal_id="G-002", title="Test", priority="high")

    def test_serialization_round_trip(self):
        original = Goal(
            goal_id="G-003",
            title="Build Minecraft base",
            description="Mega base in survival world",
            priority="casual",
            status="abandoned",
            created_at="2026-12-18T10:00:00",
            abandoned_reason="Started a new world",
        )
        restored = Goal.from_dict(original.to_dict())

        self.assertEqual(restored.goal_id, original.goal_id)
        self.assertEqual(restored.title, original.title)
        self.assertEqual(restored.description, original.description)
        self.assertEqual(restored.priority, original.priority)
        self.assertEqual(restored.status, original.status)
        self.assertEqual(restored.created_at, original.created_at)
        self.assertEqual(restored.abandoned_reason, original.abandoned_reason)


class TestGoalBoard(unittest.TestCase):
    def setUp(self):
        """Fresh 5-lane GoalBoard before every test method."""
        self.board = GoalBoard()
        self.board.add_goal(Goal(goal_id="G-001", title="Try street food", priority="casual"))
        self.board.add_goal(Goal(goal_id="G-002", title="Buy branded shoes", priority="moderate"))
        self.board.add_goal(Goal(goal_id="G-003", title="Upgrade headset", priority="moderate"))
        self.board.add_goal(Goal(goal_id="G-004", title="Secure 5th-sem internship", priority="ultimatum"))

    def test_active_lane_routing(self):
        self.assertEqual([g.goal_id for g in self.board.get_lane("casual")], ["G-001"])
        self.assertEqual([g.goal_id for g in self.board.get_lane("moderate")], ["G-002", "G-003"])
        self.assertEqual([g.goal_id for g in self.board.get_lane("ultimatum")], ["G-004"])
        self.assertEqual(self.board.get_lane("milestones"), [])
        self.assertEqual(self.board.get_lane("abandoned"), [])

    def test_complete_goal_moves_only_that_node(self):
        # G-002 is the head of 'moderate' and points to G-003.
        moved = self.board.complete_goal("G-002")

        self.assertTrue(moved)
        # G-003 must remain intact in 'moderate'.
        self.assertEqual([g.goal_id for g in self.board.get_lane("moderate")], ["G-003"])
        # G-002 alone must appear in 'milestones' (proving node.next was cleared).
        milestones = self.board.get_lane("milestones")
        self.assertEqual([g.goal_id for g in milestones], ["G-002"])
        self.assertEqual(milestones[0].status, "completed")

    def test_abandon_goal_moves_node_with_reason(self):
        moved = self.board.abandon_goal("G-001", "Moved to a different city")

        self.assertTrue(moved)
        self.assertEqual(self.board.get_lane("casual"), [])
        abandoned = self.board.get_lane("abandoned")
        self.assertEqual([g.goal_id for g in abandoned], ["G-001"])
        self.assertEqual(abandoned[0].status, "abandoned")
        self.assertEqual(abandoned[0].abandoned_reason, "Moved to a different city")

    def test_move_nonexistent_id_returns_false(self):
        self.assertFalse(self.board.complete_goal("G-999"))
        self.assertFalse(self.board.abandon_goal("G-999", "Does not exist"))
        self.assertEqual(len(self.board.to_list()), 4)


if __name__ == "__main__":
    unittest.main()