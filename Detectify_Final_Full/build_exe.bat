@echo off
title Detectify EXE Builder
echo Creating EXE for Detectify Console...
pip install pyinstaller
pyinstaller --noconfirm --onefile --console main_detectify_console.py
echo.
echo Build complete! Check the dist folder for your EXE.
pause
