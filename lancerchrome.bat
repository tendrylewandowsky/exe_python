@echo off
set /p pass=Entrez votre mot de passe :

REM Appel API Google Sheets (nécessite clé API ou OAuth)
powershell -command ^
  "$sheetId='1v0uCzLdhNr2fwc5bTjd8SVb1l0LH9Uuid-mXh7J90C8';" ^
  "$range='supervision!G19:G21';" ^
  "$url='https://sheets.googleapis.com/v4/spreadsheets/'+$sheetId+'/values/'+$range+'?key=TON_API_KEY';" ^
  "$data=(Invoke-WebRequest $url).Content | ConvertFrom-Json;" ^
  "if($data.values[0][0] -eq '%pass%'){ $ip=$data.values[1][0]; $port=$data.values[2][0]; Start-Process 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList ('--remote-debugging-port='+$port,'--remote-debugging-address='+$ip,'--user-data-dir=C:\Temp\chrome-profile') } else { Write-Host 'Authentification échouée'; exit }"
