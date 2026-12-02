from fairlib import Example

EXAMPLES = [
Example(
    "User: Source A (reliable, firsthand) reports a convoy of 12 trucks "
    "entered the port at night. Source B (unverified social media) claims "
    "the trucks carried weapons. Port records show no scheduled arrivals. "
    "Were weapons delivered?\n"
    "Thought: Source B makes the weapons claim, so I will rate it first.\n"
    "Action:\n"
    "tool_name: assess_source\n"
    "tool_input: unverified social media\n"
    "Observation: LOW reliability: matched weak-source indicator 'unverified'. "
    "Do not rely on it for a key judgment without corroboration.\n"
    "Thought: No reliable source supports the weapons claim. I will get the "
    "confidence level.\n"
    "Action:\n"
    "tool_name: rate_confidence\n"
    'tool_input: {"reliable_sources":0,"unverified_sources":1,"conflicts":0}\n'
    "Observation: low: only 0 reliable source(s) support it and there are 0 "
    "conflicting report(s). 1 unverified source(s) were not counted toward "
    "confidence.\n"
    "Thought: The weapons claim is unsupported. I will report that.\n"
    "Action:\n"
    "tool_name: final_answer\n"
    'tool_input: {"determination":"The evidence does not support that weapons '
    'were delivered. An unscheduled convoy did arrive.","confidence":"low",'
    '"key_evidence":["Reliable report of 12 trucks entering at night",'
    '"No scheduled arrivals in port records"],"alternatives":["Routine '
    'unlogged delivery"],"gaps":["Cargo contents","Convoy owner"]}'
)
]