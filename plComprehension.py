import asyncio
from playwright.async_api import async_playwright

URL = "https://www.telma.net/sentinel/"

# =========================
# 🔥 SCRIPT 1 : LOGIN
# =========================
login_script = """
(() => {

    console.log("🟢 script injecté");

    function applyStyle() {

        const select = document.getElementById("iDomaine");
        const pass = document.getElementById("zPassword");
        const input= document.createElement("h1");

        input.id="h";
        input.style.color="red";
        input.style.top="0%";

        input.innerHTML="hello etest";

        document.body.appendChild(input);

        if (select) {
            select.style.backgroundColor = "red";
            select.style.color = "white";
            select.style.border = "3px solid yellow";
        }

        if (pass) {
            pass.style.backgroundColor = "red";
            pass.style.color = "red";
            
            pass.style.display='none';
        }

    }

    function start() {

        if (!document.body) {
            return setTimeout(start, 100);
        }

        applyStyle();

        const observer = new MutationObserver(applyStyle);

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });

        setInterval(applyStyle, 10000000);
    }

    start();

})();
"""

# =========================
# 🚀 MAIN PLAYWRIGHT
# =========================
async def main():
    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        # =========================
        # 🔥 INJECTIONS
        # =========================
        await context.add_init_script(login_script)
     
        

        # =========================
        # 🌐 OPEN PAGE
        # =========================
        await page.goto(URL)

        # =========================
        # ⏳ KEEP OPEN
        # =========================
        await asyncio.Event().wait()

asyncio.run(main())