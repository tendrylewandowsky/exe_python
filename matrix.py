from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive
import csv
from playwright.async_api import async_playwright
import asyncio

# Authentification Google Drive
gauth = GoogleAuth()
gauth.LocalWebserverAuth()
drive = GoogleDrive(gauth)

# Récupère le fichier par son ID
file_id = "TON_FILE_ID"
downloaded = drive.CreateFile({'id': file_id})
downloaded.GetContentFile("instructions.csv")

# Lecture du CSV
with open("instructions.csv", newline='', encoding="utf-8") as f:
    reader = csv.DictReader(f)

    async def main():
        async with async_playwright() as p:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            page = await browser.new_page()

            for row in reader:
                action = row["Action"]
                param = row["Paramètre"]

                if action == "goto":
                    await page.goto(param)
                elif action == "inject":
                    await page.evaluate(param)
                elif action == "screenshot":
                    await page.screenshot(path=param)

            await browser.close()

    asyncio.run(main())
