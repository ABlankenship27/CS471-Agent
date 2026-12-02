"""Custom tools for the CS471 intelligence analysis agent.

The agent reads a scenario (reporting from several sources) and gives a
determination. These tools support that job by doing the parts that should be
consistent and rule-based instead of left to a small model's judgment:

  - assess_source   : how reliable is a source, from its description
  - rate_confidence : what confidence level does the evidence support

Every tool here only reads its input and returns an answer, so all of them are
READ_ONLY. Nothing changes the outside world, which means the framework is free
to run or cache them. You implement tools by subclassing AbstractTool from the
outside - never by editing fairlib.
"""

from pydantic import BaseModel, Field
from fairlib import ToolRegistry, SafeCalculatorTool
from fairlib.core.errors import ToolInvocationError
from fairlib.core.interfaces.tools import (
    AbstractTool,
    SideEffect,
    StringInput,
    ToolOutput,
)


# ---------------------------------------------------------------------------
# Tool 1: assess_source
# ---------------------------------------------------------------------------

class SourceAssessment(ToolOutput):
    """Structured reliability rating for one source."""
    reliability: str  # HIGH, MEDIUM, or LOW
    rationale: str

    def render(self) -> str:
        return f"{self.reliability} reliability: {self.rationale}"


class AssessSourceTool(AbstractTool):
    """Rate a source's reliability from a short description of it.

    This is a keyword heuristic, not real source vetting. Low-reliability
    markers win over high ones, so "unverified official statement" rates LOW.
    """

    name = "assess_source"
    description = (
        "Rate how reliable one source is. Input is a short description of the "
        "source, for example 'plant operator, firsthand' or 'anonymous forum "
        "post'. Returns HIGH, MEDIUM, or LOW reliability."
    )
    input_schema = StringInput
    output_schema = SourceAssessment
    side_effect = SideEffect.READ_ONLY

    _LOW = (
        "unreliable", "unverified", "anonymous", "unnamed", "rumor",
        "hearsay", "secondhand", "social media", "forum", "unconfirmed",
    )
    _HIGH = (
        "firsthand", "official", "records", "log", "sensor", "audit",
        "verified", "government", "reliable",
    )

    async def acall(self, tool_input: StringInput) -> SourceAssessment:
        text = (tool_input.input or "").strip().lower()
        if not text:
            raise ToolInvocationError(
                "source description was empty", tool_name=self.name
            )

        low_hit = next((m for m in self._LOW if m in text), None)
        if low_hit:
            return SourceAssessment(
                reliability="LOW",
                rationale=f"matched weak-source indicator '{low_hit}'. "
                "Do not rely on it for a key judgment without corroboration.",
            )

        high_hit = next((m for m in self._HIGH if m in text), None)
        if high_hit:
            return SourceAssessment(
                reliability="HIGH",
                rationale=f"matched strong-source indicator '{high_hit}'.",
            )

        return SourceAssessment(
            reliability="MEDIUM",
            rationale="no clear indicators either way. Treat with caution.",
        )


# ---------------------------------------------------------------------------
# Tool 2: rate_confidence
# ---------------------------------------------------------------------------

class ConfidenceInput(BaseModel):
    """Counts that describe the evidence behind ONE determination."""
    reliable_sources: int = Field(
        ge=0,
        description="Reliable sources that directly support the determination.",
    )
    unverified_sources: int = Field(
        ge=0,
        description="Unverified or weak sources that support the determination.",
    )
    conflicts: int = Field(
        ge=0,
        description="Reliable reports that contradict the determination.",
    )


class ConfidenceRating(ToolOutput):
    """Confidence level the evidence supports."""
    confidence: str  # low, moderate, or high
    rationale: str

    def render(self) -> str:
        return f"{self.confidence}: {self.rationale}"


class RateConfidenceTool(AbstractTool):
    """Turn evidence counts into a low / moderate / high confidence level.

    Simple rule of thumb (edit to match your class rubric):
      high     - 3+ reliable sources and no conflicts
      moderate - 2+ reliable sources and at most 1 conflict
      low      - everything else
    Unverified sources never raise confidence.
    """

    name = "rate_confidence"
    description = (
        "Get the confidence level (low, moderate, or high) that the evidence "
        "supports for one determination. Input is JSON with integer counts: "
        "reliable_sources, unverified_sources, conflicts."
    )
    input_schema = ConfidenceInput
    output_schema = ConfidenceRating
    side_effect = SideEffect.READ_ONLY

    async def acall(self, tool_input: ConfidenceInput) -> ConfidenceRating:
        r = tool_input.reliable_sources
        u = tool_input.unverified_sources
        c = tool_input.conflicts

        if r >= 3 and c == 0:
            level = "high"
            why = f"{r} reliable sources support it and none conflict."
        elif r >= 2 and c <= 1:
            level = "moderate"
            why = f"{r} reliable sources support it, with {c} conflicting report(s)."
        else:
            level = "low"
            why = (
                f"only {r} reliable source(s) support it and there are "
                f"{c} conflicting report(s)."
            )

        if u:
            why += f" {u} unverified source(s) were not counted toward confidence."
        return ConfidenceRating(confidence=level, rationale=why)


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

def build_tool_registry() -> ToolRegistry:
    tools = ToolRegistry()
    tools.register_tool(SafeCalculatorTool())   # counting, time spans
    tools.register_tool(AssessSourceTool())
    tools.register_tool(RateConfidenceTool())
    return tools