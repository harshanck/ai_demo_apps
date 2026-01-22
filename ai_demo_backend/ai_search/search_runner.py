import time
from agents import Runner
from ai_search.search_agent import search_agent
from ai_search.product_search import get_products_by_ids


async def run_search_agent(query: str):
    prompt = f"Query:{query}"
    return await _run_search_agent(prompt)


async def run_search_agent_with_image(image_data: str):
    prompt = (
        f"Data Extracted from Image: {image_data}\n"
        "Based on above data find matching products"
    )
    return await _run_search_agent(prompt)


async def _run_search_agent(prompt: str):
    start = time.perf_counter()
    messages = [{"role": "user", "content": prompt}]
    result = await Runner.run(search_agent, messages)
    duration = time.perf_counter() - start
    print(f"Time taken: {duration:.2f} seconds")
    print(result)

    data = result.final_output.model_dump()
    products = get_products_by_ids(data["product_ids"])
    return products
