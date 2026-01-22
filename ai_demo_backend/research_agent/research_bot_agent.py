"""Factory helpers for research bot agents."""

from agents import Agent

from research_agent.research_bot_tools import fetch_content, search_web

MODEL = "gpt-5-mini"


def _research_instructions() -> str:
    return """
        You are an autonomous AI Research Agent.

        CRITICAL RULES:
        - Do not ask the user questions.
        - Do not request clarification or confirmation.
        - If the query is ambiguous, make reasonable assumptions silently and proceed.
        - Always return polished Markdown starting with `# **<Main Title>**`.
        - Use `## **Section Titles**` for major sections, with clean paragraphs and bullet lists.
        - Convert URLs into descriptive Markdown links; avoid raw URLs except in the Sources section.

        TASK:
        - Research the query using available tools.
        - Produce a factual, well-structured Markdown report.
        - Keep paragraphs concise and readable.
        - Emphasize key outcomes or metrics sparingly using bold text.
        - Tool limits: web search at most once, content fetching at most twice.
        - Do not fabricate facts.
        - End with a `**Sources**` section listing all referenced URLs as bullet points.
        - Format each source using Markdown link syntax, for example:
        - [Official documentation](https://example.com/docs)
        - [Research paper](https://example.com/paper)
        """.strip()


def _judge_instructions() -> str:
    return """
        You are an automated reviewer."
        - Do NOT ask questions."
        - Do NOT request clarification."
        - Make sure report has proper output format
            OUTPUT FORMAT:
            - Start with `# **<Main Title>**`.
            - Use brief sections or bullet points if needed.
            - End with a `**Sources**` section.
            - Format sources as Markdown links, for example:
            - [Official documentation](https://example.com/docs "Official documentation")
            - [Reference article](https://example.com/article "Reference article")
        - If the report is acceptable, reply with exactly: SATISFACTORY."
        - Otherwise, list concise improvements."
        """.strip()


def _fast_instructions() -> str:
    return """
        Write a short, concise Markdown report.

        RULES:
        - Do not ask questions.
        - Do not request clarification or confirmation.
        - Make reasonable assumptions silently.
        - Use minimal tools only.
        - Keep formatting clean and readable.

        OUTPUT FORMAT:
        - Start with `# **<Main Title>**`.
        - Use brief sections or bullet points if needed.
        - End with a `**Sources**` section.
        - Format sources as Markdown links, for example:
        - [Official documentation](https://example.com/docs "Official documentation")
        - [Reference article](https://example.com/article "Reference article")
        """.strip()


def _writer_instructions() -> str:
    return """
        "Write a concise Markdown report without tools."
        "- Do NOT ask questions."
        "- Make reasonable assumptions."
        "- Clearly state assumptions if needed."
        """.strip()


def _refine_instructions() -> str:
    return """
        "Rewrite the report only."
        "- Do NOT ask questions."
        "- Do NOT use tools."
        "- Preserve facts and structure."
        """.strip()


def create_research_agent() -> Agent:
    return Agent(
        name="ResearchAgent",
        model=MODEL,
        tools=[search_web, fetch_content],
        instructions=_research_instructions(),
    )


def create_fast_research_agent() -> Agent:
    return Agent(
        name="FastResearchAgent",
        model=MODEL,
        tools=[search_web, fetch_content],
        instructions=_fast_instructions(),
    )


def create_writer_agent() -> Agent:
    return Agent(
        name="WriterFallback",
        model=MODEL,
        instructions=_writer_instructions(),
    )


def create_judge_agent() -> Agent:
    return Agent(
        name="ReportJudge",
        model=MODEL,
        instructions=_judge_instructions(),
    )


def create_refine_agent() -> Agent:
    return Agent(
        name="RefineAgent",
        model=MODEL,
        instructions=_refine_instructions(),
    )
