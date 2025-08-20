@echo off
SETLOCAL ENABLEDELAYEDEXPANSION
SET VENV=.venv

REM --- Ensure virtual environment ---
IF NOT EXIST %VENV% (
    echo Creating virtual environment...
    python -m venv %VENV%
)
CALL %VENV%\Scripts\activate

REM --- Install / upgrade Python deps ---
python -m pip install --upgrade pip >NUL
pip install -r requirements.txt

REM --- Check pandoc availability ---
where pandoc >NUL 2>&1
IF %ERRORLEVEL%==0 GOTO RUN_APP

echo Pandoc not detected. Attempting installation...

REM Try winget first
where winget >NUL 2>&1
IF %ERRORLEVEL%==0 (
    echo Installing pandoc via winget...
    winget install --id JohnMacFarlane.Pandoc -e --accept-source-agreements --accept-package-agreements || echo winget install failed.
    where pandoc >NUL 2>&1 && GOTO RUN_APP
)

REM Try choco
where choco >NUL 2>&1
IF %ERRORLEVEL%==0 (
    echo Installing pandoc via choco...
    choco install pandoc -y || echo choco install failed.
    where pandoc >NUL 2>&1 && GOTO RUN_APP
)

echo Could not auto-install pandoc. Please install manually from https://pandoc.org/installing.html and re-run this script.
GOTO RUN_APP

:RUN_APP
echo Launching Streamlit app...
streamlit run docuconv/app.py
ENDLOCAL
