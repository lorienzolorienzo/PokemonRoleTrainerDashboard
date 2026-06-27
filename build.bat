@echo off
echo ============================================
echo  Building Pokerole Trainer Dashboard .exe
echo ============================================
cd /d "%~dp0"

pyinstaller ^
  --onefile ^
  --windowed ^
  --name "PokeroleTrainer" ^
  --add-data "pokemon_db.json;." ^
  --icon NONE ^
  main.py

echo.
echo ============================================
if exist "dist\PokeroleTrainer.exe" (
    echo  BUILD SUCCESSFUL!
    echo  Executable: dist\PokeroleTrainer.exe
) else (
    echo  BUILD FAILED — check errors above.
)
echo ============================================
pause
