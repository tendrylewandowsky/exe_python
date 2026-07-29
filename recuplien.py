import asyncio
from playwright.async_api import async_playwright

LOGIN_URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/login"

async def main():
    async with async_playwright() as p:
        browser = await p.firefox.launch(headless=False)  # False pour voir le navigateur
        context = await browser.new_context(ignore_https_errors=True)
        page = await context.new_page()

        await page.goto(LOGIN_URL)

        # attendre que l'input soit présent
        await page.wait_for_selector("#usrID")

        print("⏳ Tu peux maintenant remplir le champ manuellement...")
        await page.wait_for_timeout(15000)  # 15 sec pour taper ton login

        # 🔥 récupérer la valeur réelle
        value = await page.locator("#usrID").input_value()
        print("Valeur input_value():", value)

        # 🔥 récupérer attribut personnalisé (Dashlane etc.)
        attr_value = await page.locator("#usrID").get_attribute("data-kwcachedvalue")
        print("data-kwcachedvalue:", attr_value)

        await browser.close()

asyncio.run(main())
