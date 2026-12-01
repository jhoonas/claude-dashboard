@echo off
rem Starts the Claude Dashboard server (if it isn't running yet) and opens the page.
where pythonw >nul 2>nul && (start "" pythonw "%~dp0server.py" & exit /b)
where pyw >nul 2>nul && (start "" pyw "%~dp0server.py" & exit /b)
echo Python 3 was not found on PATH. Install it from https://www.python.org and try again.
pause
