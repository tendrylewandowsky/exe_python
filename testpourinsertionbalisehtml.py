import asyncio
from playwright.async_api import async_playwright

URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/login"

async def main():
    async with async_playwright() as p:
        browser = await p.firefox.launch(headless=False)
        page = await browser.new_page(ignore_https_errors=True)

        await page.goto(URL)

        # Injection HTML avec input et bouton
        await page.evaluate("""
            document.body.insertAdjacentHTML("beforeend", `
                <div style="
                    position:fixed;
                    bottom:20px;
                    right:20px;
                    background:#007bff;
                    color:white;
                    padding:15px;
                    border-radius:8px;
                    z-index:9999;
                    font-family:Arial;">
                    <label>Votre note :</label><br>
                    <input id="customInput" type="text" placeholder="Commentaire"
                           style="width:100%;padding:5px;margin-top:5px;"><br><br>
                    <button id="customBtn" style="
                        padding:8px 12px;
                        background:#fff;
                        color:#007bff;
                        border:none;
                        cursor:pointer;
                        border-radius:4px;">Valider</button>
                    <p id="result" style="margin-top:10px;font-weight:bold;"></p>
                </div>
            `);

            // Action du bouton
            document.getElementById("customBtn").addEventListener("click", () => {
                const val = document.getElementById("customInput").value;
                document.getElementById("result").innerText = "Note : " + val;
            });
        """)

        await page.wait_for_timeout(60000)  # laisse le navigateur ouvert 60s

asyncio.run(main())
