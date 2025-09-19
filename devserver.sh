#!/bin/sh
source .venv/bin/activate
pip install -r requirements.txt
python -u -m flask --app main run --debug --port=8081
