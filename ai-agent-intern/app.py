from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from db import init_db, SessionLocal, Report
from agent import run_agent_and_save
import json
import io
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.secret_key = "dev-secret"
init_db()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        query = request.form.get("query")
        if not query:
            flash("Please enter a query")
            return redirect(url_for("index"))
        result = run_agent_and_save(query)
        if result.get("error"):
            flash("Error: " + result["error"])
            return redirect(url_for("index"))
        return redirect(url_for("view_report", report_id=result["id"]))

    db = SessionLocal()
    reports = db.query(Report).order_by(Report.created_at.desc()).all()
    db.close()
    return render_template("index.html", reports=reports)

@app.route("/report/<int:report_id>")
def view_report(report_id):
    db = SessionLocal()
    rpt = db.query(Report).get(report_id)
    db.close()
    if not rpt:
        return "Report not found", 404
    sources = json.loads(rpt.sources_json)
    return render_template("view.html", report=rpt, sources=sources)

# Make sure the function name matches the endpoint in url_for
@app.route("/report/<int:report_id>/download")
def download_report(report_id):
    db = SessionLocal()
    rpt = db.query(Report).get(report_id)
    db.close()
    if not rpt:
        return "Report not found", 404

    sources = json.loads(rpt.sources_json)
    content = f"Query: {rpt.query}\nCreated: {rpt.created_at}\n\nSummary:\n{rpt.summary}\n\nSources:\n"
    for s in sources:
        content += f"- {s.get('title') or s.get('link')}\n"
        snippet = s.get('snippet') or s.get('text', '')[:300]
        if snippet:
            content += f"  {snippet}\n"
        if s.get("error"):
            content += f"  Skipped: {s['error']}\n"
        content += "\n"

    buffer = io.BytesIO()
    buffer.write(content.encode("utf-8"))
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"report_{report_id}.txt",
        mimetype="text/plain"
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)
