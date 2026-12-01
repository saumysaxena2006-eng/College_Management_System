#!/bin/bash
cd "$(dirname "$0")/backend"
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo
echo "Setup finished. Now run  ./run.sh  to start the project."
