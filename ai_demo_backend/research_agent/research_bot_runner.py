"""Runner orchestration for the automated research bot."""

from agents import Agent, Runner
from agents.exceptions import MaxTurnsExceeded

from events import EventEmitter, set_emitter
from research_agent.research_bot_agent import (
    create_fast_research_agent,
    create_judge_agent,
    create_refine_agent,
    create_research_agent,
    create_writer_agent,
)

RESEARCH_MAX_TURNS = 8
JUDGE_MAX_TURNS = 3
REFINE_MAX_TURNS = 2
FAST_MAX_TURNS = 4
WRITER_MAX_TURNS = 2


async def _run_safe(agent: Agent, prompt: str, max_turns: int):
    try:
        return await Runner.run(agent, prompt, max_turns=max_turns)
    except MaxTurnsExceeded:
        return None


async def run_research_agent(query: str, emitter: EventEmitter) -> str:
    set_emitter(emitter)
    try:
        await emitter.emit("Starting research")

        research_agent = create_research_agent()
        res = await _run_safe(research_agent, query, RESEARCH_MAX_TURNS)

        if res is None:
            await emitter.emit("Research exceeded limits, switching to fast mode")
            fast_agent = create_fast_research_agent()
            res = await _run_safe(fast_agent, query, FAST_MAX_TURNS)

        if res is None:
            await emitter.emit("Live research unavailable, generating summary")
            writer = create_writer_agent()
            final = await _run_safe(writer, query, WRITER_MAX_TURNS)
            await emitter.emit("Research completed")
            return final.final_output if final else "No report generated."

        report = res.final_output

        await emitter.emit("Evaluating report quality")
        judge_agent = create_judge_agent()
        critique_res = await _run_safe(judge_agent, report, JUDGE_MAX_TURNS)

        if critique_res is None or critique_res.final_output.strip() == "SATISFACTORY":
            final_report = report
        else:
            await emitter.emit("Improving report based on feedback")
            refine_agent = create_refine_agent()
            refined = await _run_safe(refine_agent, report, REFINE_MAX_TURNS)
            final_report = refined.final_output if refined else report

        await emitter.emit("Research completed")
        return final_report
    finally:
        await emitter.close()
        set_emitter(None)
