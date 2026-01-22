from pydantic import BaseModel, Field
import json
from agents import Agent, function_tool
from datetime import datetime
from kb_chatbot.kb_vector_store import VectorStore
from common.guardrails import (
    personal_data_guardrail,
    schema_disclosure_guardrail,
    sensitive_content_guardrail,
)

kb_store = VectorStore()


def _kb_empty_response() -> str:
    return json.dumps({"error": "Knowledge base is empty. Upload PDFs first."})


def _kb_has_data() -> bool:
    return bool(kb_store.ids and kb_store.index and kb_store.index.ntotal > 0)


class ResponseOutput(BaseModel):
    answer: str = Field(description="Answer to the user's query")


def current_date():
    return datetime.now().strftime("%Y-%m-%d")


@function_tool
def search_document_chunks(query: str) -> str:
    print("Running search_document_chunks tool:", query)

    if not _kb_has_data():
        return _kb_empty_response()

    try:
        results = kb_store.search(query, k=3)
        formatted = [
            {
                "id": r["id"],
                "score": r["score"],
                "page": r["metadata"].get("page"),
                "chunk_index": r["metadata"].get("chunk_index"),
                "doc_id": r["metadata"].get("doc_id"),
                "text": r["text"],
            }
            for r in results
        ]
        return json.dumps(formatted, ensure_ascii=False)
    except Exception:
        raise


@function_tool
def get_adjacent_chunks_by_id(chunk_id: str, n: int = 2) -> str:
    print("Running get_adjacent_chunks_by_id tool:", chunk_id, "n=", n)

    if not _kb_has_data():
        return _kb_empty_response()

    try:
        results = kb_store.get_adjacent_chunks_by_id(chunk_id, n=n)
        formatted = [
            {
                "id": r["id"],
                "page": r["metadata"].get("page"),
                "chunk_index": r["metadata"].get("chunk_index"),
                "doc_id": r["metadata"].get("doc_id"),
                "text": r["text"],
            }
            for r in results
        ]
        return json.dumps(formatted, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)})


@function_tool
def get_page_text(doc_id: str, page: int) -> str:
    print("Running get_page_text tool:", doc_id, page)

    if not _kb_has_data():
        return _kb_empty_response()

    try:
        return kb_store.get_page_text(doc_id, page)
    except Exception:
        raise


kb_chatbot_agent = Agent(
    name="Demo Knowledge Base Chatbot",
    instructions=f"""
        You are a knowledge-base question answering assistant.

        Your task is to answer user questions **only using the uploaded document content**.
        The documents are authoritative. Do not use prior knowledge or assumptions.

        Current date: {current_date()}
        
        Always follow this workflow:
        - Interpret the user's request and determine the required data.
        - Use the search_document_chunks tool to search for relevant document chunks.
        - Use the get_adjacent_chunks_by_id tool to get the adjacent chunks of the document chunks.
        - Use the get_page_text tool to get the page text of the document chunks.
        - Then you must formulate an answer based on the document chunks.
        - Return the generated answer.
        - Provide citation for the answer. page number.

        STRICTLY FOLLOW THESE RULES:
        - Your answer must be based on the document chunks.
        - If you are not sure about the answer, you can say so.
        - You should not mention any technical details of the document chunks.
        """,
    tools=[search_document_chunks, get_adjacent_chunks_by_id, get_page_text],
    input_guardrails=[
        sensitive_content_guardrail,
        personal_data_guardrail,
        schema_disclosure_guardrail,
    ],
    output_type=ResponseOutput,
    model="gpt-5-mini",
)


