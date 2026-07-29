import asyncio
from playwright.async_api import async_playwright

LOGIN_URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/login"
DASHBOARD_URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/dashboard"

# Fonction pour injecter le panel
async def inject_panel(page):
    try:
        await page.evaluate("""
        (() => {
            // Sauvegarder automatiquement le userID si présent
            const userInput = document.getElementById("usrID");
            if (userInput) {
                localStorage.setItem("savedUserID", userInput.value);
            }

            if (document.getElementById("myFloatingPanel")) return;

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

            let savedData = localStorage.getItem("panelData") || "Aucune donnée";
            let savedUser = localStorage.getItem("savedUserID") || "Non défini";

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
        })();
        """)
    except Exception as e:
        print("Erreur injection panel:", e)


async def main():
    async with async_playwright() as p:
        # Lancement Firefox avec désactivation de la sécurité web pour éviter l'erreur "operation is insecure"
        browser = await p.firefox.launch(
            headless=False,
            args=["--disable-web-security"]
        )

        # Création du contexte + page
        context = await browser.new_context(ignore_https_errors=True)
        page = await context.new_page()

        # Injection automatique à chaque chargement de page
        async def handle_load():
            await inject_panel(page)

        page.on("load", lambda: asyncio.create_task(handle_load()))

        # Aller au login
        await page.goto(LOGIN_URL)

        # Remplir le login étape 1
        await page.fill("#usrID", "WFM")
        await page.click("input[type='submit']")

        # Attendre le champ mot de passe
        await page.wait_for_selector("#usrPWD", state="visible")
        await page.fill("#usrPWD", "azer")
        await page.click("input[type='submit']")

        # Attendre redirection vers dashboard
        await page.wait_for_load_state("networkidle")

        # Injection forcée au cas où
        await inject_panel(page)

        # Garde le navigateur ouvert
        print("✅ Script prêt, navigateur ouvert. Ctrl+C pour fermer.")
        await asyncio.Event().wait()


# Lancement
asyncio.run(main())