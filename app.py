from flask import Flask, render_template, request, jsonify, send_file
import requests
from bs4 import BeautifulSoup
import pdfkit
import tempfile, os

app = Flask(__name__)
ECOURTS_BASE = "https://services.ecourts.gov.in/ecourtindia_v6/?p=cause_list/"
headers = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def scrape_initial_options():
    resp = requests.get(ECOURTS_BASE, headers=headers, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    selects = {}
    for sel in soup.find_all("select"):
        key = sel.get("id") or sel.get("name") or sel.get("data-field") or "select"
        opts = []
        for opt in sel.find_all("option"):
            val = opt.get("value","").strip()
            lab = opt.get_text(strip=True)
            # include empty value too so frontend can display it
            opts.append({"value": val, "label": lab})
        selects[key] = opts
    return selects, resp.text

@app.route("/api/options", methods=["GET"])
def api_options():
    try:
        selects, _ = scrape_initial_options()
        return jsonify({"success": True, "selects": selects})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/fetch", methods=["POST"])
def api_fetch():
    data = request.json or {}
    # These keys are what the frontend sends.
    state = data.get("state")
    district = data.get("district")
    court_complex = data.get("court_complex")
    court = data.get("court")
    date = data.get("date")

    # Most sites use different param names — here we build several possible payloads and try them.
    payload_variants = [
        {"state_id": state, "district_id": district, "court_complex_id": court_complex, "court_id": court, "cause_date": date},
        {"state": state, "district": district, "court_complex": court_complex, "court": court, "date": date},
        {"stateId": state, "districtId": district, "ccId": court_complex, "courtId": court, "causeDate": date},
    ]

    last_error = None
    for payload in payload_variants:
        try:
            resp = requests.post(ECOURTS_BASE, data=payload, headers=headers, timeout=20)
            resp.raise_for_status()
            html = resp.text
            soup = BeautifulSoup(html, "html.parser")
            # Try to find main result area
            content = soup.find(id="cause_list") or soup.find(class_="cause_list") or soup.find("table") or soup
            content_html = str(content)
            with tempfile.TemporaryDirectory() as tmp:
                html_path = os.path.join(tmp, "cause_list.html")
                pdf_path = os.path.join(tmp, "cause_list.pdf")
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write("<meta charset='utf-8'>\n")
                    f.write(f"<h2>Cause List for {date}</h2>\n")
                    f.write(content_html)
                # pdfkit (wkhtmltopdf) must be installed on the system.
                pdfkit.from_file(html_path, pdf_path)
                return send_file(pdf_path, as_attachment=True, download_name=f"cause_list_{date}.pdf")
        except Exception as e:
            last_error = str(e)
            continue

    return jsonify({"success": False, "error": "All payload attempts failed. Last error: " + (last_error or "unknown")}), 500

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
