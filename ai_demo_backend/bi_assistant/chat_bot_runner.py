import time
import json
from bi_assistant.chat_bot_agent import chat_bot_agent
from bi_assistant.chart_generator import generate_chart
from bi_assistant.table_generator import generate_table
from agents import Runner


def _normalize_history(history: list[dict] | None) -> list[dict]:
    if not history:
        return []
    normalized = []
    for item in history:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role not in {"user", "assistant"}:
            continue
        if not content:
            continue
        normalized.append({"role": role, "content": content})
    return normalized


def _wrap_response(payload: dict, history: list[dict], html: str | None = None) -> dict:
    result_payload = {
        "memory": payload["memory"],
        "data": payload["data"],
        "message": payload["message"],
        "outputType": payload["outputType"],
    }
    if html:
        result_payload["html"] = html
    return {"response": result_payload, "history": history}


async def run_chat_bot_agent(query: str, history: list[dict] | None = None):
    prompt = f"""Question:{query}"""

    t0 = time.time()
    messages = _normalize_history(history)
    messages.append({"role": "user", "content": prompt})
    result = await Runner.run(chat_bot_agent, messages)
    t1 = time.time()

    print(f"Time taken: {t1 - t0}")
    print(result)

    data = result.final_output.model_dump()
    history = result.to_input_list()

    html_payload = None
    if data["outputType"] == "CHART":
        html_payload = generate_chart(json.loads(data["data"]))
    elif data["outputType"] == "TABLE":
        html_payload = generate_table(json.loads(data["data"]))

    return _wrap_response(data, history, html_payload)
