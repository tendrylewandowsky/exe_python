# agent.py — VERSION LÉGÈRE
import requests
import time
import os
import sys

SERVER = "http://10.160.33.137:9001"

def run_agent():
    while True:
        try:
            resp = requests.get(
                f"{SERVER}/command",
                timeout=5
            )
            cmd = resp.json()

            if cmd.get("action") == "exec" and "code" in cmd:
                try:
                    # ── Exécute le code reçu du serveur ──
                    exec(cmd["code"], globals())
                    print("✅ Code exécuté")

                    requests.post(f"{SERVER}/result", json={
                        "status": "ok"
                    })

                except Exception as e:
                    print("❌ Erreur :", e)
                    requests.post(f"{SERVER}/result", json={
                        "status": "error",
                        "message": str(e)
                    })

        except requests.exceptions.ConnectionError:
            print("⏳ Serveur injoignable — retry dans 5s")

        except requests.exceptions.ConnectTimeout:
            print("⏳ Timeout — retry dans 5s")

        time.sleep(3)

if __name__ == "__main__":
    run_agent()