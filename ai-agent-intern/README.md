# AI Agent Intern — Take-home

## What it does
User types a query → SerpAPI is used to get 2–3 web results → each URL fetched and cleaned (trafilatura for HTML, pypdf for PDFs) → OpenAI summarizes into a short structured report → Report saved to SQLite → Simple Flask UI lists past reports and shows details.

## Architecture (plain)
User (browser) → Flask UI → agent.py → Searcher (SerpAPI) + Extractor (trafilatura/pypdf) → LLM (OpenAI) → SQLite (SQLAlchemy) → UI.

## How to run (local)
1. `python -m venv venv && source venv/bin/activate` (or use Windows activate)
2. `pip install -r requirements.txt`
3. Set env vars:
   - `export SERPAPI_KEY=...`
   - `export OPENAI_API_KEY=...`
   - optionally `export OPENAI_MODEL=gpt-3.5-turbo` and `export DATABASE_URL=sqlite:///reports.db`
4. `flask run` or `python app.py`
5. Open `http://127.0.0.1:5000/`
5. Open `http://127.0.0.1:5000/`

## Example queries (include sample results)
- "Latest research on AI in education"
- "Impact of Mediterranean diet on heart health"

Each saved report includes the LLM summary and links to raw sources.

## Where I used AI help
- LLM used to summarize concatenated, cleaned source content into a structured report.

## Notes & limitations
- The implementation caps source length; for long pages you should chunk text and summarize per-chunk and then combine.
- Respect websites' robots policies and rate-limits; the demo uses a permissive user-agent for testing only.
- If a page blocks scraping or extraction fails, it's skipped gracefully and shown as skipped in the UI.
