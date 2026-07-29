import requests
import os, sys, tempfile, asyncio
import asyncio
import httpx
from   playwright.async_api import async_playwright

base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))

# Liste des chemins possibles pour le "bridge"
possible_bridges = [
    os.path.join(base_path, "playwright", "_impl", "_driver", "driver.exe"),
    os.path.join(base_path, "playwright", "_impl", "_driver.py"),
    os.path.join(base_path, "playwright", "_impl", "_driver.cp313-win_amd64.pyd"),  # adapte le nom exact
]

found = False
for path in possible_bridges:
    if os.path.exists(path):
        print("✅ Bridge Playwright trouvé :", path)
        found = True
        break

if not found:
    print("❌ Aucun bridge Playwright trouvé")
def run_agent():
    # resp = requests.get("http://10.160.33.137:8011/command")
    resp = requests.get("http://10.160.33.137:9001/command")
    cmd = resp.json()
    # print(f"cmd: {cmd}")
    # print("Commande reçue:", cmd["action"])

    if cmd["action"] == "exec" and "code" in cmd:
        try:
            exec(cmd["code"], globals())  # ⚠️ exécute le code reçu
            print("✅ Code exécuté")
        except Exception as e:
            print("❌ Erreur d'exécution :", e)

run_agent()
 