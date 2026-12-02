"""PLUMBING"""
import os, asyncio, json
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel
from tools import build_tool_registry
from event_handlers import subscribe_event_handlers
from examples import EXAMPLES
from typing import Literal
from fairlib import (
    configure_settings,
    HuggingFaceAdapter,
    ToolExecutor,
    WorkingMemory,
    SimpleReActPlanner,
    SimpleAgent,
    RoleDefinition,
    AgentEventBus,
    FairlibError,
    MaxStepsExceeded,
    DegradedResponse,
    PlannerParseError,
    ValidatorRejectedError,
    ValidatorError,
    FairlibError,
    Verdict,
    Example,
)

# Folder containing main.py and .env.
DEVELOPMENT_DIR = Path(__file__).resolve().parent
load_dotenv(DEVELOPMENT_DIR / ".env")

# stubbed verion of json schema validation
class FinalAnswer(BaseModel):
    determination: str
    confidence: Literal["low", "moderate", "high"]
    key_evidence: list[str]
    alternatives: list[str]
    gaps: list[str]

"""CONFIGURE THE PROMPT
summary -> reaches through the planner instance to set the role, instructions, and example
returns -> None
"""
def configure_planner_prompt(planner: SimpleReActPlanner):
    builder = planner.prompt_builder

    builder.role_definition = RoleDefinition(
    "You are an intelligence analyst. You receive a scenario made of "
    "reporting from several sources. Use only what the scenario states. "
    "Before giving a final answer, you MUST call assess_source on each "
    "source, then call rate_confidence, and use the confidence it returns. "
    "Begin your determination by directly answering the question: "
    "supported, not supported, or undetermined. "
    "State key evidence, alternative explanations drawn from the scenario, "
    "and intelligence gaps. Never invent sources, details, or evidence."
)

    builder.examples.extend(EXAMPLES)

"""ASSEMBLE THE AGENT
summary -> includes the 5 parts of a working agent: model, planner, tool registry, executor, memory
returns -> SimpleAgent
"""
def build_agent():
    # loads optional framework settings
    settings_path = Path(DEVELOPMENT_DIR) / "settings.example.yml"
    if settings_path.exists():
        configure_settings(str(settings_path))
        
    # defines the model used by this agent
    model_name = os.getenv("FAIR_LLM_DEMO_MODEL", "Qwen/Qwen2.5-7B-Instruct")
    print(f"Loading {model_name} (first run downloads the weights)...")
    llm = HuggingFaceAdapter(model_name=model_name, max_new_tokens=256)
    print("Capabilities:", llm.get_model_capabilities())
    
    tools = build_tool_registry()
    executor = ToolExecutor(tools)
    memory = WorkingMemory()
    
    planner = SimpleReActPlanner(llm, tools)
    configure_planner_prompt(planner)
    print(planner.render_system_prompt())
    
    bus = AgentEventBus()
    
    # subscribe to basic agent events
    telemetry_handles = subscribe_event_handlers(bus)

    # Assemble the pieces into a working agent.
    agent = SimpleAgent(
        llm=llm,
        planner=planner,
        tool_executor=executor,
        memory=memory,
        max_steps=10,
        # Detects the same tool call and input repeating
        repeat_signature_threshold=3,
        # Detects repeated tool failures
        consecutive_error_threshold=3,
        events = bus
    )
    
    return agent

"""VALIDATE THE FINAL ANALYSIS REPORT
stubbed
"""
async def validate_analysis_report(response: str) -> Verdict:
    print(f"[VALIDATOR] received: {response!r}")

    try:
        FinalAnswer.model_validate_json(response)
    except ValidatorError as exc:
        return Verdict.reject(
            "Return ONLY one valid JSON object with this exact shape: "
            '{"report": "your analysis here"}. '
            f"Validation error: {exc}"
        )

    return Verdict.approve()

"""RUNS THE AGENT
summary -> Run the agent and get final response
returns -> agent str response
"""
async def run_request(agent: SimpleAgent, user_request: str):
    return await agent.arun(user_request)
    
async def main():
    agent = build_agent()

    print("Agent ready. Type 'exit' to stop.")

    while True:
        user_request = input("\nYou: ").strip()

        if user_request.lower() in {"exit", "quit"}:
            break

        if not user_request:
            continue

        try:
            answer = await run_request(agent, user_request)

            print("\nAgent response:")
            print(answer)

        except ValidatorRejectedError as exc:
            print(
                f"No valid report after {exc.attempt_count} attempts."
            )
            print(f"Last response: {exc.last_response!r}")
            print(f"Last feedback: {exc.last_feedback!r}")

        except MaxStepsExceeded as exc:
            # Catches the hard stop after the agent uses all allowed steps.
            print(
                f"Agent stopped after {exc.max_steps} steps. "
                "It did not produce a final answer."
            )
            print(
                f"Partial history contains "
                f"{len(exc.partial_history)} messages."
            )

        except DegradedResponse as exc:
            # Catches a classified model/provider failure.
            print(
                f"Model request failed: kind={exc.kind}, "
                f"retryable={exc.retryable}, "
                f"should_compress={exc.should_compress}"
            )

        except PlannerParseError as exc:
            # Catches a model response that still could not be parsed after FAIRLIB's retry.
            print("The planner could not interpret the model response.")
            if exc.raw_output:
                print(f"Raw model output: {exc.raw_output!r}")

        except FairlibError as exc:
            # Catches any other FAIRLIB error not handled above.
            print(f"Other FAIRLIB error: {type(exc).__name__}: {exc}")

        except Exception as exc:
            # Catches unexpected Python errors outside FAIRLIB's taxonomy.
            print(f"Unexpected error: {type(exc).__name__}: {exc}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped.")