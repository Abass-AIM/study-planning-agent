# Conflict and Rejection Sequence (`--overbooked`)

```mermaid
sequenceDiagram
    autonumber
    actor User as Student / CLI (run.py)
    participant Coord as AgentCoordinator
    participant PlanAgent as PlanningAgent
    participant Orch as StudyPlanningOrchestrator
    participant Planner as Planner
    participant Cal as CalendarPort (Fake + Logging)
    participant Repo as SQLiteStudyRepository
    participant Mem as SQLiteMemoryStore
    participant Ref as ReflectionAgent

    User->>Coord: run(student, 3 assignments)
    Coord->>PlanAgent: execute(student, 3 assignments)
    PlanAgent->>Orch: generate_plan(student, 3 assignments)
    Orch->>Repo: save_student, save_assignments, create_request()
    Orch->>Mem: append("State: Observing", request_id)
    Orch->>Cal: get_availability()
    Cal-->>Orch: 2 slots (Mon 14:00-16:00, Tue 10:00-12:00)
    Orch->>Repo: log_tool_call(..., "SUCCESS", "2 slots returned")
    Orch->>Mem: append("Calendar availability received", request_id)
    Orch->>Planner: create_plan(student, 3 assignments, 2 slots)
    Planner-->>Orch: StudyPlan (3 items, duplicate slot on Mon 14:00-16:00)
    Orch->>Repo: save_plan(plan)
    Orch->>Mem: append("State: Completed", request_id)
    Orch-->>PlanAgent: candidate plan (state=Completed)
    PlanAgent-->>Coord: candidate plan

    Coord->>Ref: review(3 assignments, candidate plan)
    Ref-->>Coord: ReflectionResult(accepted=False, issues=["duplicate calendar slot detected"])
    Coord->>Mem: append("Reflection rejected the generated study plan: duplicate calendar slot detected", request_id)
    Coord-->>User: plan + verdict (last_approved=False)
    User->>User: print_outcome() -> VERDICT NOT APPROVED (REJECTED); schedule suppressed
