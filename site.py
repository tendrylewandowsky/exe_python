import asyncio
from playwright.async_api import async_playwright

LOGIN_URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/login"
DASHBOARD_URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/dashboard"

async def inject_panel(page):
    await page.evaluate("""
        (() => {

            // --- Sauvegarder automatiquement le userID ---
            const userInput = document.getElementById("usrID");
            if (userInput) {
                localStorage.setItem("savedUserID", userInput.value);
            }

            if (document.getElementById("myFloatingPanel")) return;

            // --- Créer le panneau flottant ---
            const panel = document.createElement("div");
            panel.id = "myFloatingPanel";
            panel.style.position = "fixed";
            panel.style.top = "20px";
            panel.style.right = "20px";
            panel.style.width = "260px";
            panel.style.background = "#111";
            panel.style.color = "white";
            panel.style.padding = "15px";
            panel.style.borderRadius = "8px";
            panel.style.zIndex = "999999";

            // --- Récupérer les données depuis le localStorage ---
            const savedData = localStorage.getItem("panelData") || "Aucune donnée";
            const savedUser = localStorage.getItem("savedUserID") || "Non défini";

            panel.innerHTML = `
                <h3>🚀 Panel Hermes</h3>
                <p><b>UserID:</b> ${savedUser}</p>
                <p id="panelContent">${savedData}</p>
                <input id="panelInput" type="text" placeholder="Écrire..." style="width:100%; margin-top:5px;">
                <button id="saveBtn" style="margin-top:8px; width:100%;">Sauvegarder</button>
            `;

            document.body.appendChild(panel);

            document.getElementById("saveBtn").onclick = function() {
                const value = document.getElementById("panelInput").value;
                localStorage.setItem("panelData", value);
                document.getElementById("panelContent").textContent = value;
            };

            // --- Masquer le dashboard uniquement ---
            if (window.location.href.includes("/dashboard")) {
                if (!document.getElementById("siteOverlay")) {
                    const overlay = document.createElement("div");
                    overlay.id = "siteOverlay";
                    overlay.style.position = "fixed";
                    overlay.style.top = 0;
                    overlay.style.left = 0;
                    overlay.style.width = "100%";
                    overlay.style.height = "100%";
                    overlay.style.background = "black";
                    overlay.style.opacity = "0.9";
                    overlay.style.zIndex = "999998";  // juste en dessous du panneau
                    document.body.appendChild( );
                }
            }

        })();
    """)


async def main():
    async with async_playwright() as p:
        browser = await p.firefox.launch(headless=False)
        page = await browser.new_page(ignore_https_errors=True)

        # Réinjecte le panneau à chaque chargement
        page.on("load", lambda: asyncio.create_task(inject_panel(page)))

        # --- Login ---
        await page.goto(LOGIN_URL)
        await page.fill("#usrID", "WFM")
        await page.click("input[type='submit']")

        await page.wait_for_selector("#usrPWD", state="visible")
        await page.fill("#usrPWD", "azer")
        await page.click("input[type='submit']")

        # --- Dashboard ---
        await page.wait_for_load_state("networkidle")
        await inject_panel(page)  # Forcer injection au cas où

        # Garde le navigateur ouvert
        await asyncio.Event().wait()

asyncio.run(main())
