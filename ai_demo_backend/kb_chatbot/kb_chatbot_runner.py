import time
from agents import Runner
from kb_chatbot.kb_chatbot_agent import kb_chatbot_agent


async def run_kb_chatbot_agent(query: str):
    prompt = f"""Query:{query}"""
    t0 = time.time()
    messages = [{"role": "user", "content": prompt}]
    result = await Runner.run(kb_chatbot_agent, messages)
    t1 = time.time()

    print(f"Time taken: {t1 - t0}")
    print(result)

    data = result.final_output
    data = data.model_dump()
    return data
