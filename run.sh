#!/bin/bash
cd "$(dirname "$0")/backend"
source venv/bin/activate
echo "Open http://127.0.0.1:8000 in your browser (press CTRL+C to stop)"
uvicorn main:app --reload
