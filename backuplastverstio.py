import asyncio
from playwright.async_api import async_playwright

LOGIN_URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/login"

async def inject_script(page):
    await page.evaluate("""
        // 🔹 Fonction format date jj/mm/aaaa hh:mm:ss
        function formatDateTime(date) {
            const pad = (n) => n.toString().padStart(2, '0');
            return pad(date.getDate()) + '/' +
                   pad(date.getMonth() + 1) + '/' +
                   date.getFullYear() + ' ' +
                   pad(date.getHours()) + ':' +
                   pad(date.getMinutes()) + ':' +
                   pad(date.getSeconds());
        }

        // 🔹 Stocker l'heure de début UNE SEULE FOIS
        if (!window.startTimeStored) {
            window.startTimeStored = new Date();
        }

        if (!document.getElementById("customPanel")) {
            const panel = document.createElement("div");
            panel.id = "customPanel";
            panel.style.position = "fixed";
            panel.style.top = "0";
            panel.style.right = "0";
            panel.style.width = "320px";
            panel.style.height = "100vh";
            panel.style.background = "#f4f4f4";
            panel.style.padding = "20px";
            panel.style.borderLeft = "2px solid #ccc";
            panel.style.zIndex = "9999";
            panel.style.fontFamily = "Arial";

            panel.innerHTML = `
                <h3>Suivi Traitement</h3>
                <label>Note :</label><br>
                <input id="customInput" type="text" placeholder="Commentaire"><br><br>
                <p id="result" style="margin-top:10px;font-weight:bold;"></p>
            `;

            document.body.appendChild(panel);
        }

        window.formSubmitted = false;
        const form = document.querySelector("form");

        // 🔹 Éviter d'ajouter plusieurs listeners
        if (form && !form.dataset.listenerAdded) {
            form.dataset.listenerAdded = "true";

            form.addEventListener("submit", function() {
                window.formSubmitted = true;
                window.endTimeStored = new Date();

                const diffMs = window.endTimeStored - window.startTimeStored;
                const diffMinutes = Math.floor(diffMs / 60000);
                const hours = Math.floor(diffMinutes / 60);
                const minutes = diffMinutes % 60;

                const result = document.getElementById("result");
                if (result) {
                    result.innerText = "Durée : " + hours + "h " + minutes + "min";
                }
            });
        }
    """)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(ignore_https_errors=True)
        page = await context.new_page()

        while True:
            print("\n🔄 Chargement page login...")
            await page.goto(LOGIN_URL)
            await page.wait_for_selector("#usrID")

            # Injecter panneau + timer
            await inject_script(page)

            print("⏳ En attente du submit (illimité)...")
            await page.wait_for_function(
                "window.formSubmitted === true",
                timeout=0
            )

            print("✅ Submit détecté !")

            # 🔹 Récupération des données
            login_value = await page.locator("#usrID").input_value()
            note_value = await page.locator("#customInput").input_value()

            start_value = await page.evaluate("""
                formatDateTime(window.startTimeStored)
            """)

            end_value = await page.evaluate("""
                formatDateTime(window.endTimeStored)
            """)

            print("👤 Login :", login_value)
            print("📝 Note :", note_value)
            print("🕒 Début :", start_value)
            print("🕓 Fin :", end_value)

            # Attendre redirection
            await page.wait_for_load_state("load")
            print("➡ Redirection vers :", page.url)

            await asyncio.sleep(3)

            print("↩ Retour automatique vers login...\n")

            # 🔹 Reset pour prochaine boucle
            await page.evaluate("""
                window.startTimeStored = new Date();
                window.formSubmitted = false;
            """)

asyncio.run(main())
