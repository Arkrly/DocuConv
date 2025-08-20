# DocuConv

Local, offline document-to-PDF batch converter with a Streamlit UI.

## Features
- Supported input formats: .docx, .txt, .md, .rtf, .xlsx, .pptx, .odt, .ods, .odp
- Batch up to 5 files, total size <= 10MB
- Per-file PDF download buttons
- 100% local (no external API calls)
- Simple UI with progress indication and reset
- Docker support (optional)

## Requirements
- Python 3.11+ (not required globally if using provided scripts)
- Pandoc (installed automatically in Docker, required on host for best conversions). For Windows local usage install from https://pandoc.org/ (optional; basic fallback PDF still works).

## Quick Start

### Option 1: Make (recommended)
```
make run
```
This will create a virtual environment, install dependencies, and launch the app in your browser.

### Option 2: Setup Script (Windows)
```
./scripts/setup.bat
```

### Option 3: Setup Script (Linux / macOS)
```
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### Option 4: Manual
```
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
streamlit run docuconv/app.py
```

### Option 5: Docker
```
docker build -t docuconv .
docker run --rm -p 8501:8501 docuconv
```
Then open http://localhost:8501

## How to Run
Choose one of the following methods:

### 1. With Make (auto setup + run)
```bash
make run
```
Streams the app to http://localhost:8501 after creating `.venv`.

### 2. Windows Batch Script
```powershell
scripts\setup.bat
```
Creates venv, installs deps, starts Streamlit.

### 3. Linux / macOS Shell Script
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 4. Manual Commands
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
streamlit run docuconv/app.py
```

### 5. Docker
```bash
docker build -t docuconv .
docker run --rm -p 8501:8501 docuconv
```
Then open http://localhost:8501 in your browser.

### 6. Editable Dev Install (optional)
Create a pyproject and install in editable mode if you later package it:
```bash
pip install -e .
```
(Not yet required; project runs directly.)

### Windows Script Pandoc Auto-Install
The `scripts/setup.bat` will attempt to install Pandoc automatically:
1. Check if `pandoc` already in PATH.
2. Try `winget install JohnMacFarlane.Pandoc`.
3. Fallback to `choco install pandoc -y` if Chocolatey exists.
4. If both fail, it instructs manual installation.

To skip auto-install attempts (already installed but not yet on PATH for current shell), open a new terminal after installing Pandoc, or add its directory to PATH before running the script.

## Usage
1. Upload up to 5 supported files (drag & drop or file picker)
2. Click "Convert to PDF"
3. Download each resulting PDF individually
4. Press Reset to clear state

## Conversion Notes
- Pandoc is used where possible. Some formats convert to Markdown then rendered via a simple PDF text renderer as fallback.
- Complex layouts (tables, slides formatting) may degrade in fallback mode.

## Project Structure
```
DocuConv/
  docuconv/
    app.py              # Streamlit UI
    __init__.py
    converters/
      core.py           # Conversion and validation logic
  requirements.txt
  Makefile
  Dockerfile
  scripts/
    setup.bat
    setup.sh
  README.md
```

## Development
```
make venv
make install
# Optional: update dependencies
pip install <package>
make freeze  # update requirements.lock snapshot
```
Run linting / formatting (suggested tools not bundled):
- Ruff / Black / MyPy (add as needed)

## Error Handling
- Validates extension, count, and aggregate size before processing
- Each file reports its own conversion error without stopping others

## Contributing
1. Fork & branch
2. Ensure changes run locally (`make run`)
3. Open PR with description of changes

## License
Add your preferred license here.

## Privacy
All processing stays local; no network calls are performed.
