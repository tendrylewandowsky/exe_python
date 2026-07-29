import asyncio
from playwright.async_api import async_playwright

URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/login"

async def main():
    async with async_playwright() as p:
        browser = await p.firefox.launch(headless=False)
        page = await browser.new_page(ignore_https_errors=True)

        await page.goto(URL)

        # 1️⃣ remplir login
        await page.fill("#usrID", "WFM")

        # 2️⃣ cliquer pour passer à l'étape suivante
        await page.click("input[type='submit']")

        # 3️⃣ attendre que le champ password apparaisse
        await page.wait_for_selector("#usrPWD", state="visible")

        # 4️⃣ remplir mot de passe
        await page.fill("#usrPWD", "azer")

        # 5️⃣ cliquer sur S’identifier
        await page.click("input[type='submit']")

        # attendre que le dashboard soit chargé
        await page.wait_for_load_state("networkidle")

        # 6️⃣ aller sur le dashboard (si nécessaire)
        await page.goto("https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/dashboard")
        await page.wait_for_load_state("networkidle")

        # 7️⃣ injecter la balise
        await page.evaluate("""
            const newElement = document.createElement("h1");
            newElement.textContent = "TEST PLAYWRIGHT 🚀";
            newElement.style.color = "red";
            newElement.style.position = "fixed";
            newElement.style.top = "20px";
            newElement.style.left = "20px";
            newElement.style.zIndex = "9999";
            document.body.appendChild(newElement);
        """)

        # 8️⃣ attendre indéfiniment pour garder le navigateur ouvert
        await asyncio.Event().wait()

asyncio.run(main())
