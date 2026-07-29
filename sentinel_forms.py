import asyncio
from playwright.async_api import async_playwright

# URLs
URL = "https://www.telma.net/sentinel-v2/login"
FORMS = "https://docs.google.com/forms/d/e/1FAIpQLSfaDAQoF3lRc5RURkfuGkHkO5i9h-Kn2W6zm4nMr0U4yrbVqw/viewform?embedded=true"

# Chemin vers Chrome (si tu veux utiliser ton Chrome installé)
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

async def main():
    async with async_playwright() as p:
        # Contexte isolé 1
        # ctx1 = await p.chromium.launch_persistent_context(
        #     user_data_dir=r"C:\temp\iso1",
        #     executable_path=CHROME_PATH,
        #     headless=False
        # )
        # page1 = await ctx1.new_page()
        # await page1.goto("https://google.com")

        # Contexte isolé 2
        ctx2 = await p.chromium.launch_persistent_context(
            user_data_dir=r"C:\temp\iso2",
            executable_path=CHROME_PATH,
            headless=False
        )
        page2 = await ctx2.new_page()
        await page2.goto(URL)

        # Injection de l’iframe Forms dans Telma
        js_code = f"""
        var iframe = document.createElement('iframe');
        iframe.src = '{FORMS}';
        iframe.style.width = '600px';
        iframe.style.height = '400px';
        iframe.style.border = '2px solid red';
        document.body.insertBefore(iframe, document.body.firstChild);
        """
        await page2.evaluate(js_code)

        # Garder les fenêtres ouvertes 60s
        # await page1.wait_for_timeout(60000)
        await page2.wait_for_timeout(60000)

        # Fermer les contextes
        # await ctx1.close()
        await ctx2.close()

if __name__ == "__main__":
    asyncio.run(main())
