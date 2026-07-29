@echo off
cd /d "D:\Utilisateurs\tendrinomena1\Desktop\PROJECT\localxpose"

:loop
echo Lancement du tunnel LocalXpose...
REM On lance le tunnel et on capture le lien généré dans loclx_url.txt
for /f "tokens=3" %%A in ('loclx.exe tunnel http 5000 ^| find "http://"') do set LINK=%%A
echo %LINK% > loclx_url.txt
echo Nouveau lien : %LINK%

REM Garde le tunnel ouvert
timeout /t 10

REM Vérifie si le tunnel s’est arrêté (on relance au besoin)
tasklist | findstr loclx.exe >nul
if errorlevel 1 (
    echo Tunnel arrêté, redemarrage...
) 

goto loop
