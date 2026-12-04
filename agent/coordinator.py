from agent.states import AgentState  # Reuse the established request-state vocabulary.


class AgentCoordinator:  # Control planning first, followed by conditional reflection.
    def __init__(self, planning_agent, reflection_agent, memory):  # Inject role and memory dependencies.
        self.planning_agent = planning_agent  # Specialist responsible for generating a plan.
        self.reflection_agent = reflection_agent  # Specialist responsible for reviewing that plan.
        self.memory = memory  # Persist coordination outcomes through the existing memory port.
        self.last_reflection = None  # Store the most recent ReflectionResult when reflection runs.
        self.last_approved = False  # Track whether the final review approved the plan.

    def run(self, student, assignments):  # Execute one deterministic multi-agent workflow.
        self.last_reflection = None  # Reset review state at the start of a run.
        self.last_approved = False  # Reset approval state at the start of a run.
        request_id = getattr(self.planning_agent.orchestrator, "last_request_id", None)  # Read request ID if exposed.
        print("COORDINATOR -> planning phase started")  # Mark the planning phase in the trace.
        plan = self.planning_agent.execute(student, assignments)  # Ask for a candidate result.
        request_id = getattr(self.planning_agent.orchestrator, "last_request_id", request_id)  # Capture created request ID.
        state = self.planning_agent.orchestrator.state  # Read the actual terminal workflow state.
        if state != AgentState.COMPLETED:  # Never approve missing-input or failed requests.
            print(f"COORDINATOR -> reflection skipped because planning state is {state.value}")  # Explain.
            self.memory.append(f"Coordination stopped before reflection: {state.value}", request_id=request_id)  # Save evidence.
            return plan  # Preserve the original controlled result.

        print("COORDINATOR -> reflection phase started")  # Mark the second specialist phase.
        reflection = self.reflection_agent.review(assignments, plan)  # Inspect the candidate plan.
        self.last_reflection = reflection  # Expose review evidence for callers and CLI presentation.
        for check in reflection.checks:  # Surface every successful check.
            print(f"REFLECTION CHECK -> {check}")  # Print check evidence.
        for issue in reflection.issues:  # Surface each discovered issue.
            print(f"REFLECTION ISSUE -> {issue}")  # Print rejection evidence.

        if reflection.accepted:  # Accept a candidate with no issues.
            self.last_approved = True  # Mark final review verdict as approved.
            print("REFLECTION -> ACCEPTED")  # Make the decision visible.
            self.memory.append("Reflection accepted the generated study plan", request_id=request_id)  # Persist acceptance.
        else:  # Preserve a rejected candidate as a visible, non-approved result.
            self.last_approved = False  # Explicitly mark final review verdict as not approved.
            reason_summary = "; ".join(reflection.issues) if reflection.issues else "unspecified conflict"
            print(f"REFLECTION -> REJECTED ({reason_summary})")  # Make rejection and reason visible to the caller.
            self.memory.append(  # Save all rejection reasons for later inspection.
                f"Reflection rejected the generated study plan: {reason_summary}",
                request_id=request_id,
            )  # Complete the persistent rejection event.

        print("COORDINATOR -> completed")  # Mark the end of coordination.
        return plan  # Keep the existing StudyPlan return contract; inspect verdict/reflection separately.
