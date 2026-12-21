@echo off
setlocal
title ORBIT Aquaverse 11 - Local Preview
pushd "%~dp0" >nul 2>&1
if errorlevel 1 goto folder_error

set "ORBIT_PREVIEW_PYTHON="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>&1
if not errorlevel 1 set "ORBIT_PREVIEW_PYTHON=py -3"
if defined ORBIT_PREVIEW_PYTHON goto preview
python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>&1
if not errorlevel 1 set "ORBIT_PREVIEW_PYTHON=python3"
if defined ORBIT_PREVIEW_PYTHON goto preview
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>&1
if not errorlevel 1 set "ORBIT_PREVIEW_PYTHON=python"
if defined ORBIT_PREVIEW_PYTHON goto preview

echo Python 3.8 or newer was not found.
echo Install Python 3 from https://www.python.org/downloads/
echo Then reopen this launcher, or open a terminal in this folder and run:
echo.
echo py -3 -m http.server 8000 --bind 127.0.0.1 --directory .
echo.
echo No software has been installed and no files have been uploaded.
popd
pause
exit /b 1

:preview
echo ORBIT Aquaverse 11 - local review
echo.
echo Website:     http://127.0.0.1:8000/
echo Management:  http://127.0.0.1:8000/management.html
echo Team:        http://127.0.0.1:8000/team.html
echo.
echo Open the website address in your browser after the server starts.
echo Keep this window open. Press Ctrl+C here to stop the preview.
echo This serves this computer only. It does not publish or use a Netlify update.
echo.
%ORBIT_PREVIEW_PYTHON% -m http.server 8000 --bind 127.0.0.1 --directory .
set "ORBIT_PREVIEW_RESULT=%ERRORLEVEL%"
echo.
echo The preview has stopped.
if not "%ORBIT_PREVIEW_RESULT%"=="0" echo If port 8000 was in use, stop the other preview or follow the manual command in README.md with port 8001.
popd
pause
exit /b %ORBIT_PREVIEW_RESULT%

:folder_error
echo The package folder could not be opened.
echo Extract the complete ZIP into a local folder and try again.
pause
exit /b 1
