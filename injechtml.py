import asyncio
from playwright.async_api import async_playwright
from db import init_db, check_user

URL_LOGIN = "https://www.telma.net/sentinel/index.php?module=authCrm&action=login:form"

URL_TARGET = "https://www.telma.net/sentinel/cims/index.php?module=cims&action=TicketSearch:index"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        init_db()

        await page.goto(URL_LOGIN)

        # =========================
        # 🔥 INJECTION 1 : LOGIN
        # =========================
        await context.add_init_script("""
        (() => {

            function createLogin() {

                if (document.getElementById("my-overlay")) return;
                if (localStorage.getItem("auth") === "true") return;

                const overlay = document.createElement("div");
                overlay.id = "my-overlay";

                overlay.style = `
                    position:fixed;
                    top:0;left:0;
                    width:100%;
                    height:100%;
                    background:black;
                    z-index:999999;
                    display:flex;
                    justify-content:center;
                    align-items:center;
                `;

                overlay.innerHTML = `
                    <div style="background:white;padding:20px;text-align:center;">
                        <h3>Login</h3>
                        <input id="login_user"><br><br>
                        <input id="login_pass" type="password"><br><br>
                        <button id="login_btn">Login</button>
                        <p id="msg" style="color:red;"></p>
                    </div>
                `;

                document.body.appendChild(overlay);

                document.getElementById("login_btn").onclick = () => {
                    const user = document.getElementById("login_user").value;
                    const pass = document.getElementById("login_pass").value;

                    window.pyLogin(user, pass);
                };
            }

            window.addEventListener("load", createLogin);

        })();
        """)

        # =========================
        # 🔥 INJECTION 2 : TICKET UI
        # =========================
        await context.add_init_script("""
        (() => {

            function createTicketUI() {

                if (localStorage.getItem("auth") !== "true") return;
                if (document.getElementById("status-panel")) return;

                const panel = document.createElement("div");
                panel.id = "status-panel";

                panel.style = `
                    position:fixed;
                    top:20px;
                    right:20px;
                    background:white;
                    padding:15px;
                    z-index:999999;
                    border-radius:10px;
                    box-shadow:0 0 10px rgba(0,0,0,0.3);
                `;

                panel.innerHTML = `
                    <h4>Status</h4>

                    <label><input type="radio" name="status" value="traitement"> Traitement</label><br>
                    <label><input type="radio" name="status" value="pause"> Pause</label><br>
                    <label><input type="radio" name="status" value="deco"> Déconnexion</label><br>

                    <button style="margin-top:5px;">NEW REQUEST</button>

                    <div id="pause-box" style="display:none;margin-top:10px;">
                        <hr>
                        <label><input type="radio" name="pause" value="dej"> Déj</label><br>
                        <label><input type="radio" name="pause" value="boisson"> Boisson</label><br>
                        <label><input type="radio" name="pause" value="autre"> Autre</label><br>
                    </div>
                `;

                document.body.appendChild(panel);

                document.querySelectorAll('input[name="status"]').forEach(r => {
                    r.onchange = (e) => {
                        const box = document.getElementById("pause-box");

                        if (e.target.value === "pause") {
                            box.style.display = "block";
                        } else {
                            box.style.display = "none";
                        }
                    };
                });
            }

            window.addEventListener("load", createTicketUI);

        })();
        """)

        # =========================
        # 🔥 CHRONO GLOBAL (AJOUTÉ)
        # =========================
        await context.add_init_script("""
        (() => {

            function createChrono() {

                if (document.getElementById("chrono-box")) return;

                const box = document.createElement("div");
                box.id = "chrono-box";

                box.style = `
                    position:fixed;
                    top:10px;
                    left:10px;
                    background:black;
                    color:white;
                    padding:10px;
                    z-index:9999999;
                    border-radius:6px;
                    font-size:14px;
                `;

                 box.innerHTML = `
                   
                    
                    <input type="text" id="chrono">
                   
                `;                                    

                document.body.appendChild(box);

                function update() {

                    if (localStorage.getItem("auth") !== "true") return;

                    const start = localStorage.getItem("start_time");
                    if (!start) return;

                    const diff = Date.now() - parseInt(start);

                    const sec = Math.floor(diff / 1000) % 60;
                    const min = Math.floor(diff / 60000) % 60;
                    const hour = Math.floor(diff / 3600000);

                    chrono.value= `⏱ ${hour}h ${min}m ${sec}s`;
                }

                setInterval(update, 1000);
            }

            window.addEventListener("load", createChrono);

        })();
        """)

        # =========================
        # 🔥 LOGIN PYTHON
        # =========================
        async def handle_login(user, password):
            print("LOGIN:", user, password)

            if check_user(user, password):
                print("✅ OK")

                await page.evaluate("""
                    localStorage.setItem("auth", "true");

                    if (!localStorage.getItem("start_time")) {
                        localStorage.setItem("start_time", Date.now());
                    }

                    document.getElementById("my-overlay")?.remove();
                """)

                await page.goto(URL_TARGET)

            else:
                print("❌ FAIL")

                await page.evaluate("""
                    document.getElementById("msg").innerText = "Erreur login";
                """)

        await page.expose_function("pyLogin", handle_login)

        await asyncio.Event().wait()

asyncio.run(main())