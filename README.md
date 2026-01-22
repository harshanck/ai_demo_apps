# AI Demo Apps

These are few simple AI app demo samples built with FastAPI, React and OpenAI Agent SDK.

## Backend

### Setup

```bash
cd ai_demo_backend
pip install -r requirements.txt
```

Environment:

- `OPENAI_API_KEY`

Run:

```bash
python main.py
```

### Apps

**BI Assistant (SQL + Charts)**  
Uses a SQLite database (`chinook.sqlite`) and schema (`db_model.json`) to turn
natural language into SQL. `chat_bot_agent.py` defines the prompt and SQL tool,
and `chat_bot_runner.py` formats outputs into chart/table/text payloads for the
UI. `ai_demo_backend/bi_assistant/update_db.py` shifts all `InvoiceDate` values so
the latest invoice is about 3 days behind today. This keeps demo dashboards
feeling current without altering the dataset shape.

**AI Product Search (Text + Image)**  
`product_search.py` queries `products.sqlite` with keyword/color filters.
`search_agent.py` selects the most relevant product IDs and `search_runner.py`
expands them into full records. `visual_search.py` uses GPT-5 vision to describe
clothing in an uploaded image and convert that into search keywords.

**Knowledge Base Chatbot (PDF RAG)**  
`kb_extractor.py` extracts PDF pages with Docling and PyPDF2, chunks text, and
enforces size limits. `kb_vector_store.py` builds a FAISS index using OpenAI
embeddings. `kb_chatbot_agent.py` retrieves relevant chunks and answers strictly
from the uploaded documents with page citations.

**Research Agent (Web + Review)**  
`research_bot_tools.py` runs DuckDuckGo search, HTTP fetching, and Docling PDF
conversion. `research_bot_runner.py` orchestrates research, judge, and refine
steps, while streaming status updates over SSE.

## Frontend

### Setup

```bash
cd ai_demo_frontend
npm install
npm run dev
```

## Tech Stack

- Backend: FastAPI, Pydantic, OpenAI Agents, FAISS, Docling, DuckDuckGo, BeautifulSoup, OpenAI, OpenAI Agent SDK
- Frontend: React, Vite
