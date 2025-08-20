#!/usr/bin/env bash
set -euo pipefail
VENV=.venv
if [ ! -d "$VENV" ]; then
  python3 -m venv "$VENV"
fi
source "$VENV"/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run docuconv/app.py
