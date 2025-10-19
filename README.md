# eCourts Cause List Downloader (Flask) - v2

This improved starter project includes run scripts and a Dockerfile.

Files:
- app.py: Flask backend that scrapes and attempts multiple payloads.
- templates/index.html: Frontend UI.
- requirements.txt: Python deps.
- Dockerfile: Build image with wkhtmltopdf included (debian package).
- run.sh / run.bat: Convenience scripts for Linux/macOS and Windows.

Important:
- You MUST have `wkhtmltopdf` installed locally for PDF generation to work if not using Docker.
- To test quickly without installing wkhtmltopdf, use Docker provided in the Dockerfile.

Run (Linux/macOS):
```bash
chmod +x run.sh
./run.sh
```

Run (Windows):
Double-click run.bat

Docker build & run:
```bash
docker build -t ecourts-flask:latest .
docker run -p 5000:5000 ecourts-flask:latest
```

If you still get errors, copy the error message here and I will fix the code accordingly. If the site changes form fields, please open DevTools -> Network when submitting the form on the eCourts page and paste the form payload here so I can adapt the payload keys.
