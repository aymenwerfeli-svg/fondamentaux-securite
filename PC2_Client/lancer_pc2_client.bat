@echo off
chcp 65001 >nul
echo ============================================================
echo   LANCEMENT PC 2 - SIMULATION OUVERTURE IMAGE PIEGEE
echo ============================================================
cd /d "%~dp0"
python src\simulateur_client.py --image dist\photo_piegee.jpg
pause
