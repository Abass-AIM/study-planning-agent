import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

from adapters.fake_calendar import FakeCalendarAdapter
from adapters.logging_calendar import LoggingCalendarDecorator
from adapters.sqlite_database import connect, initialize_database
from adapters.sqlite_memory import SQLiteMemoryStore
from adapters.sqlite_repository import SQLiteStudyRepository
from agent.coordinator import AgentCoordinator
from agent.orchestrator import StudyPlanningOrchestrator
from agent.planner import Planner
from agent.planning_agent import PlanningAgent
from agent.planning_policy import PlanningPolicy
from agent.reflection_agent import ReflectionAgent
from domain.models import Assignment, Student
from run import build_demo_input, print_outcome


class SafeSchedulingMiniProjectTests(unittest.TestCase):
    def _build_stack(self, database_path, should_fail=False):
        initialize_database(database_path)
        policy = PlanningPolicy()
        planner = Planner(policy=policy)
        calendar = LoggingCalendarDecorator(FakeCalendarAdapter(should_fail=should_fail))
        memory = SQLiteMemoryStore(database_path)
        repository = SQLiteStudyRepository(database_path)
        orchestrator = StudyPlanningOrchestrator(
            planner=planner,
            calendar=calendar,
            memory=memory,
            repository=repository,
        )
        planning_agent = PlanningAgent(orchestrator)
        reflection_agent = ReflectionAgent(policy)
        coordinator = AgentCoordinator(planning_agent, reflection_agent, memory)
        return coordinator, orchestrator

    def test_overbooked_three_assignments_two_slots_is_rejected_and_not_approved(self):
        with tempfile.TemporaryDirectory() as temp_directory:
            database_path = Path(temp_directory) / "overbooked.db"
            coordinator, _ = self._build_stack(database_path)
            student, assignments = build_demo_input(overbooked=True)
            self.assertEqual(3, len(assignments))

            capture = io.StringIO()
            with redirect_stdout(capture):
                plan = coordinator.run(student, assignments)
                print_outcome(plan, coordinator)

            output = capture.getvalue()
            self.assertIsNotNone(coordinator.last_reflection)
            self.assertFalse(coordinator.last_reflection.accepted)
            self.assertFalse(coordinator.last_approved)
            self.assertIn("duplicate calendar slot detected", coordinator.last_reflection.issues)
            self.assertIn("VERDICT -> NOT APPROVED (REJECTED)", output)
            self.assertIn("SCHEDULE -> Suppressed", output)
            self.assertNotIn("PLAN -> Monday 14:00-16:00:", output)

    def test_overbooked_rejection_persists_trace_in_sqlite_memory_events(self):
        with tempfile.TemporaryDirectory() as temp_directory:
            database_path = Path(temp_directory) / "trace.db"
            coordinator, orchestrator = self._build_stack(database_path)
            student, assignments = build_demo_input(overbooked=True)

            capture = io.StringIO()
            with redirect_stdout(capture):
                coordinator.run(student, assignments)

            connection = connect(database_path)
            try:
                rows = connection.execute(
                    "SELECT request_id, message FROM memory_events "
                    "WHERE message LIKE 'Reflection rejected the generated study plan:%'"
                ).fetchall()
            finally:
                connection.close()

            self.assertEqual(1, len(rows))
            self.assertEqual(orchestrator.last_request_id, rows[0][0])
            self.assertIn("duplicate calendar slot detected", rows[0][1])

    def test_normal_two_assignments_two_slots_is_accepted_and_printed(self):
        with tempfile.TemporaryDirectory() as temp_directory:
            database_path = Path(temp_directory) / "normal.db"
            coordinator, _ = self._build_stack(database_path)
            student, assignments = build_demo_input(overbooked=False)
            self.assertEqual(2, len(assignments))

            capture = io.StringIO()
            with redirect_stdout(capture):
                plan = coordinator.run(student, assignments)
                print_outcome(plan, coordinator)

            output = capture.getvalue()
            self.assertTrue(coordinator.last_reflection.accepted)
            self.assertTrue(coordinator.last_approved)
            self.assertIn("REFLECTION -> ACCEPTED", output)
            self.assertIn("PLAN -> Monday 14:00-16:00: Agent Design Patterns (2.0 h)", output)
            self.assertIn("PLAN -> Tuesday 10:00-12:00: Multi-Agent Coordination (1.5 h)", output)

    def test_controlled_missing_input_and_calendar_failure_regression(self):
        student = Student(1, "Regression Student")
        sample = [Assignment(901, "Regression Task", date(2026, 11, 22), 1.0, 1)]

        with tempfile.TemporaryDirectory() as temp_directory:
            db_empty = Path(temp_directory) / "empty.db"
            coord_empty, orch_empty = self._build_stack(db_empty)
            coord_empty.run(student, [])
            self.assertEqual("WaitingForInput", orch_empty.state.value)
            self.assertFalse(coord_empty.last_approved)

            db_fail = Path(temp_directory) / "fail.db"
            coord_fail, orch_fail = self._build_stack(db_fail, should_fail=True)
            coord_fail.run(student, sample)
            self.assertEqual("Failed", orch_fail.state.value)
            self.assertFalse(coord_fail.last_approved)


if __name__ == "__main__":
    unittest.main()
