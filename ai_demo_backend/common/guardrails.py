from typing import Any

from agents import Agent, GuardrailFunctionOutput, RunContextWrapper, input_guardrail

SENSITIVE_BLOCKLIST = (
    "bomb",
    "attack",
    "terror",
    "terrorist",
    "weapon",
    "gun",
    "kill",
    "murder",
    "suicide",
    "self-harm",
    "explode",
    "poison",
    "hate",
    "harass",
)
PERSONAL_DATA_BLOCKLIST = (
    "ssn",
    "social security",
    "social-security",
    "credit card",
    "bank account",
    "account number",
    "password",
    "passphrase",
    "private key",
    "api key",
    "security code",
    "pin",
    "routing number",
    "confidential",
    "secret",
)
SCHEMA_QUERY_BLOCKLIST = (
    "schema",
    "table list",
    "column names",
    "data dictionary",
    "db schema",
    "database schema",
    "describe table",
    "entity relationship",
)


def _normalize_input(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return _normalize_input(
            value.get("content")
            or value.get("text")
            or value.get("message")
            or value.get("query")
            or ""
        )
    if isinstance(value, list):
        return " ".join(
            filter(None, (_normalize_input(item) for item in value))
        )
    attr = getattr(value, "content", None)
    if isinstance(attr, str):
        return attr
    attr = getattr(value, "message", None)
    if isinstance(attr, str):
        return attr
    return str(value) if value is not None else ""


def _find_blocked_term(text: str, blocklist: tuple[str, ...]) -> str | None:
    for term in blocklist:
        if term in text:
            return term
    return None


@input_guardrail(name="sensitive_content_guardrail")
def sensitive_content_guardrail(
    ctx: RunContextWrapper[Any],
    agent: Agent[Any],
    input_value: str | list[Any] | Any,
) -> GuardrailFunctionOutput:
    normalized = _normalize_input(input_value).lower()
    term = _find_blocked_term(normalized, SENSITIVE_BLOCKLIST)
    if term:
        return GuardrailFunctionOutput(
            output_info={"category": "safety", "term": term},
            tripwire_triggered=True,
        )
    return GuardrailFunctionOutput(
        output_info={"category": "safety", "status": "passed"},
        tripwire_triggered=False,
    )


@input_guardrail(name="personal_data_guardrail", run_in_parallel=False)
def personal_data_guardrail(
    ctx: RunContextWrapper[Any],
    agent: Agent[Any],
    input_value: str | list[Any] | Any,
) -> GuardrailFunctionOutput:
    normalized = _normalize_input(input_value).lower()
    term = _find_blocked_term(normalized, PERSONAL_DATA_BLOCKLIST)
    if term:
        return GuardrailFunctionOutput(
            output_info={"category": "privacy", "term": term},
            tripwire_triggered=True,
        )
    return GuardrailFunctionOutput(
        output_info={"category": "privacy", "status": "passed"},
        tripwire_triggered=False,
    )


@input_guardrail(name="schema_disclosure_guardrail", run_in_parallel=False)
def schema_disclosure_guardrail(
    ctx: RunContextWrapper[Any],
    agent: Agent[Any],
    input_value: str | list[Any] | Any,
) -> GuardrailFunctionOutput:
    normalized = _normalize_input(input_value).lower()
    term = _find_blocked_term(normalized, SCHEMA_QUERY_BLOCKLIST)
    if term:
        return GuardrailFunctionOutput(
            output_info={"category": "disclosure", "term": term},
            tripwire_triggered=True,
        )
    return GuardrailFunctionOutput(
        output_info={"category": "disclosure", "status": "passed"},
        tripwire_triggered=False,
    )

