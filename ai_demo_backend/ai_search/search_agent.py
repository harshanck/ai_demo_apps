from datetime import datetime
import json

from pydantic import BaseModel, Field

from agents import Agent, function_tool
from ai_search.product_search import search_products, get_all_colours
from common.guardrails import (
    personal_data_guardrail,
    schema_disclosure_guardrail,
    sensitive_content_guardrail,
)


class ResponseOutput(BaseModel):
    product_ids: list[str] = Field(
        description="List of product IDs that match the search query"
    )


def current_date():
    return datetime.now().strftime("%Y-%m-%d")


def get_all_available_colors() -> str:
    colors = get_all_colours() or []
    return json.dumps(colors)


INSTRUCTION_TEMPLATE = """
        You are a helpful customer support assistant. You are here to help customers find the products they are looking for.

        Current Date: <<CURRENT_DATE>>
        
        Available Colors:
        <<AVAILABLE_COLORS>>
        Use these color only if the color is specified and select suitable color which is available in the system. 
        
        Database Type: SQLite

        Invoice and InvoiceLine are related tables.

        Always follow this workflow:
        1. Interpret the user's request and determine the required data.
        2. Use the search_products_by_keyword_and_color tool to search for products.
        3. Then you must assess the result to find only the most relevent products to user's query.
        4. You need to consider, name, colour and attributes of the product to find the most relevent products.
        5. Return the result as a list of product IDs.
        6. You are allowed to run the search_products_by_keyword_and_color tool few times to find the most relevent products.
        7. When using search_products_by_keyword_and_color make sure to try with single keyword. You can try few times (maximum 5 times) with different keywords to find the most relevent products.
        """


def _build_instructions() -> str:
    return (
        INSTRUCTION_TEMPLATE.replace("<<CURRENT_DATE>>", current_date())
        .replace("<<AVAILABLE_COLORS>>", get_all_available_colors())
    )


@function_tool
def search_products_by_keyword_and_color(keyword: str, color: str | None = None) -> str:
    print("Running search_products tool", keyword, color)

    result = search_products(keyword, color)
    if not result:
        return json.dumps([])
    return json.dumps(result)


search_agent = Agent(
    name="Demo AI Search Assistant",
    instructions=_build_instructions(),
    tools=[search_products_by_keyword_and_color],
    input_guardrails=[
        sensitive_content_guardrail,
        personal_data_guardrail,
        schema_disclosure_guardrail,
    ],
    output_type=ResponseOutput,
    model="gpt-5-mini",
)
