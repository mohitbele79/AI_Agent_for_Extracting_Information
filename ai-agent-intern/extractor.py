# extractor.py
import requests, io, re
from pypdf import PdfReader
import trafilatura
from readability import Document

HEADERS = {'User-Agent': 'Mozilla/5.0 (compatible; AgentBot/1.0)'}

def fetch_url(url: str, timeout: int = 15):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        return r
    except Exception as e:
        return {"error": f"fetch_failed: {str(e)}"}

def extract_from_response(resp):
    content_type = resp.headers.get("Content-Type", "").lower()
    if "application/pdf" in content_type or resp.url.lower().endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(resp.content))
            pages = [p.extract_text() or "" for p in reader.pages]
            text = "\n\n".join(pages)
            return {"text": text}
        except Exception as e:
            return {"error": f"pdf_extract_failed: {e}"}
    else:
        # try trafilatura
        try:
            extracted = trafilatura.extract(resp.text, include_tables=False)
            if extracted:
                return {"text": extracted}
        except Exception:
            pass
        # fallback to readability -> strip tags
        try:
            doc = Document(resp.text)
            summary_html = doc.summary()
            plain = re.sub("<[^<]+?>", "", summary_html)
            return {"text": plain}
        except Exception as e:
            return {"error": f"html_extract_failed: {e}"}

def fetch_and_extract(url: str):
    resp = fetch_url(url)
    if isinstance(resp, dict) and "error" in resp:
        return resp
    return extract_from_response(resp)
