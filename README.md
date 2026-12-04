# Study Planning Agent

**Course:** Software Engineering and AI Agent Fundamentals
**Course code:** GAINBAN-SZOFMEIN-1
**Project type:** Semester laboratory project

## About This Repository

This repository contains the semester project and laboratory artefacts for the Software Engineering and AI Agent Fundamentals course.

The project is developed incrementally. Each laboratory adds software engineering documentation, models, source code, tests, or AI-agent-related components.


## Current Repository Structure

```text
study-planning-agent/
+-- adapters/
¦   +-- __init__.py
¦   +-- fake_calendar.py
¦   +-- logging_calendar.py
¦   +-- sqlite_database.py
¦   +-- sqlite_memory.py
¦   +-- sqlite_repository.py
+-- agent/
¦   +-- __init__.py
¦   +-- coordinator.py
¦   +-- orchestrator.py
¦   +-- planner.py
¦   +-- planning_agent.py
¦   +-- planning_policy.py
¦   +-- reflection_agent.py
¦   +-- reflection_demo.py
¦   +-- states.py
+-- db/
¦   +-- schema.sql
+-- docs/
¦   +-- architecture/
¦   ¦   +-- agent-architecture.md
¦   ¦   +-- architecture-decisions.md
¦   ¦   +-- interfaces.md
¦   ¦   +-- README.md
¦   ¦   +-- system-architecture.md
¦   +-- behavior/
¦   ¦   +-- activity-diagram.md
¦   ¦   +-- README.md
¦   ¦   +-- sequence-diagram.md
¦   ¦   +-- state-machine-diagram.md
¦   +-- data-model/
¦   ¦   +-- conceptual-model.md
¦   ¦   +-- mapping.md
¦   ¦   +-- normalization.md
¦   ¦   +-- queries.md
¦   ¦   +-- README.md
¦   ¦   +-- relational-schema.md
¦   +-- design-patterns/
¦   ¦   +-- code-review-checklist.md
¦   ¦   +-- patterns.md
¦   ¦   +-- README.md
¦   ¦   +-- solid-review.md
¦   ¦   +-- traceability.md
¦   +-- mini-project/
¦   ¦   +-- design.md
¦   ¦   +-- requirements.md
¦   ¦   +-- sequence.md
¦   ¦   +-- testing-and-evaluation.md
¦   +-- models/
¦   ¦   +-- class-diagram.md
¦   ¦   +-- database-diagram.md
¦   ¦   +-- object-diagram.md
¦   ¦   +-- package-diagram.md
¦   ¦   +-- README.md
¦   ¦   +-- use-case-diagram.md
¦   +-- project-management/
¦   ¦   +-- daily-scrum-log.md
¦   ¦   +-- definition-of-done.md
¦   ¦   +-- product-backlog.md
¦   ¦   +-- README.md
¦   ¦   +-- retrospective.md
¦   ¦   +-- sprint-board.md
¦   ¦   +-- sprint-plan.md
¦   ¦   +-- sprint-review.md
¦   ¦   +-- xp-tdd-notes.md
¦   +-- testing/
¦   ¦   +-- acceptance-scenarios.md
¦   ¦   +-- agent-evaluation.md
¦   ¦   +-- README.md
¦   ¦   +-- tdd-cycle.md
¦   ¦   +-- test-strategy.md
¦   +-- requirements.md
¦   +-- stakeholdres.md
¦   +-- use-cases.md
¦   +-- user-stories.md
+-- domain/
¦   +-- __init__.py
¦   +-- models.py
+-- factories/
¦   +-- __init__.py
¦   +-- calendar_factory.py
+-- notes/
¦   +-- week1.md
+-- ports/
¦   +-- __init__.py
¦   +-- calendar_port.py
¦   +-- memory_store.py
¦   +-- study_repository.py
+-- tests/
¦   +-- __init__.py
¦   +-- test_acceptance_workflows.py
¦   +-- test_agent_coordination.py
¦   +-- test_calendar_integration.py
¦   +-- test_planning_policy.py
¦   +-- test_reflection_agent.py
¦   +-- test_safe_scheduling_mini_project.py
¦   +-- test_system_planning.py
+-- .gitignore
+-- __init__.py
+-- agent_memory.json
+-- agent_output.txt
+-- evaluate_agent.py
+-- inspect_database.py
+-- lab_agent.py
+-- README.md
+-- run.py
