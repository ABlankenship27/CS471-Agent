from fairlib import (
    AgentEventBus,
    AgentStepEvent,
    ToolCallPreEvent,
    ToolCallPostEvent,
    LoopGuardTrippedEvent,
    GuardType,
    DegradedResponseEvent,
    PlannerParseErrorEvent,
)

"""LOG AGENT STEPS
summary -> prints information about each reasoning step
returns -> None
"""
def on_step(event: AgentStepEvent):
    print(
        f"[STEP] {event.step}/{event.max_steps} "
        f"({event.history_length} messages)"
    )

"""LOG TOOL CALL STARTS
summary -> prints the tool and input before execution
returns -> None
"""
def on_tool_pre(event: ToolCallPreEvent):
    print(
        f"[TOOL START] {event.tool_name} "
        f"input={event.tool_input!r}"
    )

"""LOG TOOL CALL RESULTS
summary -> prints the successful result or typed error from a failed tool call
returns -> None
"""
def on_tool_post(event: ToolCallPostEvent):
    if event.succeeded:
        print(
            f"[TOOL END] {event.tool_name}: SUCCESS "
            f"observation={event.observation!r}"
        )
    else:
        error = event.error

        if error is not None:
            print(
                f"[TOOL END] {event.tool_name}: FAILED "
                f"type={type(error).__name__} "
                f"kind={getattr(error, 'kind', None)} "
                f"message={error}"
            )
        else:
            print(
                f"[TOOL END] {event.tool_name}: FAILED "
                f"observation={event.observation!r}"
            )

"""LOG LOOP GUARD WARNINGS
summary -> reports repeated tool calls or repeated tool failures
returns -> None
"""
def on_loop_guard(event: LoopGuardTrippedEvent):
    print(
        f"[LOOP GUARD] {event.guard_type} triggered at step "
        f"{event.step}: {event.count}/{event.threshold}"
    )

"""LOG MODEL DEGRADATION EVENTS
summary -> reports model/provider failures before the exception reaches main
returns -> None
"""
def on_degraded(event: DegradedResponseEvent):
    print(
        f"[MODEL ERROR] kind={event.kind} "
        f"retryable={event.retryable} "
        f"should_compress={event.should_compress}"
    )

"""LOG PLANNER PARSE EVENTS
summary -> reports model responses that the planner could not parse
returns -> None
"""
def on_planner_parse_error(event: PlannerParseErrorEvent):
    print(
        f"[PLANNER PARSE ERROR] attempt={event.attempt} "
        f"will_retry={event.will_retry} "
        f"step={event.step}"
    )

"""SUBSCRIBE EVENT HANDLERS
summary -> connects all event callbacks to the agent event bus
returns -> list of subscription handles
"""
def subscribe_event_handlers(bus: AgentEventBus):
    return [
        bus.subscribe(AgentStepEvent, on_step),
        bus.subscribe(ToolCallPreEvent, on_tool_pre),
        bus.subscribe(ToolCallPostEvent, on_tool_post),
        bus.subscribe(LoopGuardTrippedEvent, on_loop_guard),
        bus.subscribe(DegradedResponseEvent, on_degraded),
        bus.subscribe(PlannerParseErrorEvent, on_planner_parse_error),
    ]