@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt pyinstaller || goto :error
py -m PyInstaller --noconfirm --onefile --noconsole --name MovieRoulette --add-data "locales;locales" --add-data "assets;assets" --hidden-import pygame._sdl2.video --icon assets/icons/app.ico main.py || goto :error
echo.
echo Done: dist\MovieRoulette.exe
pause
exit /b 0
:error
echo Build failed
pause
exit /b 1
