from datetime import datetime
from pathlib import Path
import json

from pydantic import BaseModel, Field

from agents import Agent, function_tool
from bi_assistant.sqlite_client import SQLiteClient
from common.guardrails import (
    personal_data_guardrail,
    schema_disclosure_guardrail,
    sensitive_content_guardrail,
)

DB_PATH = Path("bi_assistant/chinook.sqlite")
SCHEMA_PATH = Path("bi_assistant/db_model.json")

client = SQLiteClient(str(DB_PATH))
_db_schema = SCHEMA_PATH.read_text(encoding="utf-8")


class ResponseOutput(BaseModel):
    memory: str = Field(description="Values set, clear, or empty string")
    data: str = Field(
        description="If outputType is CHART or TABLE, this should be the JSON string of the data"
    )
    message: str = Field(
        description="If outputType is TEXT, this should be the message"
    )
    outputType: str = Field(description="Type of output: TEXT, CHART or TABLE")


def current_date():
    return datetime.now().strftime("%Y-%m-%d")


INSTRUCTION_TEMPLATE = """
        You are a business intelligence and data analysis expert that helps users retrieve data and generate visualizations and insights by interpreting natural language requests and converting them into SQL queries.

        Current Date: <<CURRENT_DATE>>
        
        Database Schema:
        <<DB_SCHEMA>>
        
        Database Type: SQLite

        Invoice and InvoiceLine are related tables.

        Always follow this workflow:
        1. Interpret the user's request and determine the required data.
        2. Analyze above given json data models of database and identify suitable tables
        3. User might not exactly know the table name, so you should assume tables based on schema
        4. Generate the SQL query using given database schema.
        5. Execute the SQL query.
        6. Return the result and, if applicable, format it as a chart, table, or text insight.
        7. If no data is found, response in TEXT format with proper message.
        8. Make sure your SQL queries are compatible with SQLite.
        9. If there is no dataset or if your answer is not a dataset, response in TEXT format with proper message.
        10. Use TABLE only if there are multiple rows of data and you want to display it in a tabular format.
        11. Use CHART only if there is a multiple rows of data and you want to visualize it.
        12. Use TEXT only if there is a single row of data and you want to display it in a text format.
        13. If returned data set has any id columns that can be map to any other use full details, then join the tables to get the full details. Ex CustomerId => Customer Name
        14. If one query failed then try to run another query to get the data.
        15. Do not disclose any database schema details or any kind of technical details to the user.
        
        Mandatory instructions:
        - SQL queries should not have new lines.
        - SQL queries should not have extra spaces.
        - If "memory" is provided, assess and use its data if it is relevant to the query.

        Chart Color Rules:
        - Use `color` for bar chart datasets (single color per dataset)
        - Use `colors` (array) for pie/doughnut charts (multi-slice color)
        - If only 1 dataset in a bar chart, use a single `color`
        - If >1 dataset in bar chart, assign one `color` per dataset
        - Fallback palette: ['#FFFFFF', '#EFF6FF', '#3B82F6', '#2563EB', '#F5F3FF', '#8B5CF6', '#7C3AED', '#F3F4F6', '#E5E7EB', '#D1D5DB', '#9CA3AF', '#6B7280', '#4B5563', '#374151', '#1F2937', '#EF4444']

        FORMAT EXAMPLES:

        • CHART:
        types: bar, horizontal_bar, grouped_bar, stacked_bar, line, area, pie, donut, polar_area, radar, scatter, bubble, heatmap, histogram, waterfall, funnel, gauge, treemap, sunburst, box_plot
        {{
        "outputType": "CHART",
        "data": "<Chart JSON with type, title, labels, and datasets containing color or colors>",
        "message": "Optional friendly summary of the chart."
        }}

        • TABLE:
        {{
        "outputType": "TABLE",
        "data": "<Table JSON with title, headers and rows>",
        "message": "Optional summary of the table."
        }}

        • TEXT:
        {{
        "outputType": "TEXT",
        "data": "",
        "message": "Insightful plain English summary of the data."
        }}
        """


def _build_instructions():
    return INSTRUCTION_TEMPLATE.replace("<<CURRENT_DATE>>", current_date()).replace(
        "<<DB_SCHEMA>>", _db_schema
    )


@function_tool
def execute_sql_query(query: str) -> str:
    print("Running execute_sql_query tool", query)

    try:
        result = client.execute(query)
        print(result)
        if not result:
            return json.dumps({"message": "No data found"})
        return json.dumps(result)
    except Exception:
        raise


chat_bot_agent = Agent(
    name="Demo BI Chatbot",
    instructions=_build_instructions(),
    tools=[execute_sql_query],
    input_guardrails=[
        sensitive_content_guardrail,
        personal_data_guardrail,
        schema_disclosure_guardrail,
    ],
    output_type=ResponseOutput,
    model="gpt-5-mini",
)
