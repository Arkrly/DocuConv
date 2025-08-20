VENV?=.venv
PYTHON?=python
PIP?=$(VENV)/Scripts/pip.exe
STREAMLIT=$(VENV)/Scripts/streamlit.exe
APP=docuconv/app.py

.PHONY: help venv install run clean freeze

help:
	@echo "Targets: venv, install, run, clean, freeze"

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

run: install
	$(STREAMLIT) run $(APP)

freeze:
	$(PIP) freeze > requirements.lock

clean:
	rmdir /S /Q $(VENV) 2>nul || true
	del /Q requirements.lock 2>nul || true
