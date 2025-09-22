# agent.py
import os, json
import google.generativeai as genai
from searcher import serpapi_search
from extractor import fetch_and_extract
from db import SessionLocal, Report
from dotenv import load_dotenv
load_dotenv()


genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def summarize_with_llm(query, sources_texts):
    prompt = (
        f"Create a short structured report (title, 3 bullet key findings, "
        f"short summary, confidence notes, and list of source links) for: {query}\n\nSources:\n"
    )
    for s in sources_texts:
        prompt += f"---\nURL: {s['link']}\n{s['text'][:1500]}\n\n"

    model = genai.GenerativeModel("gemini-1.5-flash")  # free & fast
    response = model.generate_content(prompt)
    return response.text.strip()

def run_agent_and_save(query: str):
    try:
        hits = serpapi_search(query, num_results=3)
    except Exception as e:
        return {"error": f"search_failed: {e}"}

    sources = []
    for hit in hits:
        res = fetch_and_extract(hit["link"])
        if "error" in res:
            hit["error"] = res["error"]
            continue
        hit["text"] = res.get("text", "")[:200000]
        sources.append(hit)

    if not sources:
        return {"error": "no_sources_extracted"}

    try:
        summary = summarize_with_llm(query, sources)
    except Exception as e:
        return {"error": f"llm_failed: {e}"}

    db = SessionLocal()
    rpt = Report(query=query, summary=summary, sources_json=json.dumps(sources))
    db.add(rpt)
    db.commit()
    db.refresh(rpt)
    db.close()

    return {"id": rpt.id, "summary": summary, "sources": sources}
