# Safe Scheduling and Agent Reflection — Requirements & Traceability

## Product Story
As a student, I want the study-planning agent to warn me when it cannot produce a conflict-free schedule, so that I do not follow a misleading or overlapping plan.

## Acceptance Criteria
* **AC-01 (Normal Success):** Given two valid assignments and two distinct calendar slots, when a plan is requested, then both items are scheduled, reflection accepts the plan, and the original success flow continues to work.
* **AC-02 (Overbooked Conflict & Non-Approval):** Given three assignments and only two distinct calendar slots, when a plan is requested, then the conflict is detected, the final outcome is **NOT APPROVED**, and the user sees the rejection reason rather than a misleading approved schedule.
* **AC-03 (Durable SQLite Rejection Evidence):** Given the AC-02 rejection, when the workflow finishes, then SQLite (`memory_events`) contains a durable reflection-rejection event linked to the request that identifies the scheduling conflict.
* **AC-04 (Missing Input):** Given no assignments, when planning is requested, then the agent reaches `WaitingForInput` without calling the calendar or falsely accepting a plan.
* **AC-05 (Calendar Failure):** Given an unavailable calendar provider, when planning is requested, then the agent reaches `Failed`, preserves the failure trace in SQLite, and produces no approved study plan.
* **AC-06 (Regression Suite):** Given the updated source, when the automated `unittest` suite runs, then all earlier Week 11 tests still pass and at least three new tests pass, including the overbooked case.

## Design Assumptions
* `FakeCalendarAdapter` deterministically returns two unique time slots (`Monday 14:00-16:00` and `Tuesday 10:00-12:00`) unless configured to fail.
* `PlanningPolicy` caps individual session duration at `2.0` hours and rejects negative session durations.
* `Planner` schedules assignments in `(priority, deadline)` order; when assignment count exceeds available distinct slots, slot reuse occurs and is caught by `ReflectionAgent` rather than hidden as an approved plan.
* No external LLM API or paid cloud service is required for deterministic verification.

## Requirement-to-Code and Test Traceability

| Requirement | Code / Module Touchpoints | Automated Test Coverage |
| :--- | :--- | :--- |
| **AC-01** | `run.py`, `agent/planner.py`, `agent/reflection_agent.py`, `agent/coordinator.py` | `tests/test_safe_scheduling_mini_project.py::test_normal_two_assignments_two_slots_is_accepted_and_printed`, `tests/test_agent_coordination.py`, `tests/test_system_planning.py` |
| **AC-02** | `run.py` (`--overbooked`, `print_outcome`), `agent/coordinator.py`, `agent/reflection_agent.py` | `tests/test_safe_scheduling_mini_project.py::test_overbooked_three_assignments_two_slots_is_rejected_and_not_approved` |
| **AC-03** | `agent/orchestrator.py` (`last_request_id`), `agent/coordinator.py`, `adapters/sqlite_memory.py` | `tests/test_safe_scheduling_mini_project.py::test_overbooked_rejection_persists_trace_in_sqlite_memory_events` |
| **AC-04** | `agent/orchestrator.py`, `agent/coordinator.py`, `run.py` (`--no-assignments`) | `tests/test_safe_scheduling_mini_project.py::test_controlled_missing_input_and_calendar_failure_regression`, `tests/test_acceptance_workflows.py` |
| **AC-05** | `agent/orchestrator.py`, `agent/coordinator.py`, `adapters/fake_calendar.py`, `run.py` (`--calendar-fail`) | `tests/test_safe_scheduling_mini_project.py::test_controlled_missing_input_and_calendar_failure_regression`, `tests/test_acceptance_workflows.py`, `tests/test_calendar_integration.py` |
| **AC-06** | `tests/test_safe_scheduling_mini_project.py` + all existing `tests/test_*.py` | `py -m unittest discover -s tests -v` (17/17 passing) |
