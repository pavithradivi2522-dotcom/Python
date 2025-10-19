#!/bin/bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "Make sure wkhtmltopdf is installed and on PATH."
python app.py
