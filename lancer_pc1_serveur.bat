@echo off
chcp 65001 >nul
echo ============================================================
echo   LANCEMENT PC 1 - MONITEUR PEDAGOGIQUE (PORT 5555)
echo ============================================================
cd /d "%~dp0"
python src\moniteur_serveur.py --port 5555
pause
