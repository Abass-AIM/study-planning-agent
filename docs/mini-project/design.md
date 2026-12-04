# Safe Scheduling and Agent Reflection — Design Decision

## Design Decision
We keep the Week 11 architecture (`CalendarPort`, `CalendarAdapterFactory`, `LoggingCalendarDecorator`, `PlanningPolicy`, `Planner`, `StudyPlanningOrchestrator`, `PlanningAgent`, `ReflectionAgent`, `AgentCoordinator`, and SQLite adapters) intact and separate **plan generation state** (`AgentState.COMPLETED`) from **post-reflection review verdict** (`coordinator.last_reflection`, `coordinator.last_approved`, and explicit CLI verdict rendering).

When `ReflectionAgent` flags a conflict (such as `duplicate calendar slot detected` under `--overbooked`), `AgentCoordinator`:
1. Marks `last_approved = False` and records `last_reflection`.
2. Persists a durable rejection event (`Reflection rejected the generated study plan: ...`) into `memory_events` correlated with `request_id`.
3. Allows the CLI layer (`print_outcome` in `run.py`) to suppress approved-plan presentation and display an explicit `VERDICT -> NOT APPROVED (REJECTED)` warning with the conflict reason.

## What Happens to an Invalid / Conflicting Candidate
* During `--overbooked`, `Planner` still creates the deterministic candidate plan for all three assignments across two slots so `ReflectionAgent` can audit coverage, session hours, and slot uniqueness transparently.
* Because `ReflectionAgent.review(...)` detects the duplicate slot (`slot_values` has 3 items over 2 distinct slots), `accepted` is `False` and `issues` includes `"duplicate calendar slot detected"`.
* Even though the orchestrator records internal plan generation (`AgentState.COMPLETED`), the final review verdict is **not approved**, `memory_events` preserves the rejection reason with `request_id`, and `run.py` does not print the candidate schedule as an approved plan.

## Files Changed / Added
* `run.py`: Added `--overbooked` deterministic scenario (3 assignments vs. 2 slots) and `print_outcome(...)` safe verdict display.
* `agent/orchestrator.py`: Exposed `last_request_id` on `StudyPlanningOrchestrator` to correlate post-planning review memory events with the planning request.
* `agent/coordinator.py`: Exposed `last_reflection` and `last_approved`, passed `request_id` to `memory.append(...)`, and formatted rejection output clearly.
* `inspect_database.py`: Added `MEMORY EVENT` output so persisted memory/rejection traces are directly visible during inspection.
* `tests/test_safe_scheduling_mini_project.py`: Added 4 new `unittest` tests covering overbooked rejection/non-approval, SQLite rejection trace persistence, normal acceptance, and missing-input / calendar-failure regression.
* `docs/mini-project/*.md` & `README.md`: Added mini-project documentation, Mermaid sequence diagram, 5-scenario evaluation, and updated repository overview.

## Key Dependencies
* Python 3 standard library (`unittest`, `sqlite3`, `io`, `tempfile`, `pathlib`, `datetime`, `sys`).
* Existing project domain, port, factory/decorator, and SQLite adapter modules.
