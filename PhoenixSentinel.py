import asyncio
import os, sys, tempfile, asyncio
import httpx
from playwright.async_api import async_playwright
from datetime import datetime
# from db import (
#     init_db,
#     check_user,
#     insertion,
#     insertion_traitement,
#     insertion_status,
# )

URL        = "https://www.telma.net/sentinel-v2/login"
LOGIN_FILE = "http://127.0.0.1:8000/login"
TRAITEMENT_URL = "http://127.0.0.1:8000/traitement"
STATUT_DATA_URL = "http://127.0.0.1:8000/status_data"

# =========================
# ⏱ CHRONO
# =========================   
chrono_script = """
(() => {

function createChrono() {

    if (document.getElementById("chrono-box")) return;

    const box = document.createElement("div");
    box.id = "chrono-box";
    box.style = `
        position:fixed; top:10px; left:10px;
        background:black; color:white;
        padding:10px; border-radius:6px; z-index:999999999;
    `;
    box.innerHTML = `
        <input id="chrono" readonly
            style="background:black;color:white;border:none;width:120px;">
    `;
    document.body.appendChild(box);

    setInterval(() => {
        if (localStorage.getItem("auth") !== "true") return;
        const start = localStorage.getItem("start_record");
        if (!start) return;
        const diff = Date.now() - parseInt(start);
        const sec  = Math.floor(diff / 1000) % 60;
        const min  = Math.floor(diff / 60000) % 60;
        const hour = Math.floor(diff / 3600000);
        const el   = document.getElementById("chrono");
        if (el) el.value = `⏱ ${hour}h ${min}m ${sec}s`;
    }, 1000);
}

window.addEventListener("load", createChrono);

})();
"""


# =========================
# 🔥 PLUGIN TICKET
# =========================
pluggin = """
(() => {

function getTextContentByXpath(xpath) {
    try {
        const result = document.evaluate(
            xpath, document, null,
            XPathResult.FIRST_ORDERED_NODE_TYPE, null
        );
        return result.singleNodeValue?.textContent?.trim() || null;
    } catch(err) {
        console.log(err);
        return null;
    }
}

function manageSidebar() {
    const sidebar = document.querySelector("#sidebar");
    if (!sidebar) return;
    sidebar.style.display =
        location.href.includes("traitement/record") ? "none" : "block";
}

// =========================
// SOUMETTRE STATUT EN COURS
// =========================
async function submitStatus(statusOverride) {

    const start  = localStorage.getItem("status_start");
    const status = statusOverride
        || localStorage.getItem("agent_status")
        || "attente";
    const user   = localStorage.getItem("user") || "test";

    if (!start) return;
    if (localStorage.getItem("auth") !== "true") return;

    const end = Date.now();

    try {
        await window.pyStatus({
            user:   user,
            status: status,
            start:  Number(start),
            end:    Number(end)
        });
        console.log("✅ STATUT SOUMIS :", status);
    } catch(err) {
        console.log("❌ ERREUR SUBMIT STATUT :", err);
    }
}

function createTicketUI() {

    manageSidebar();

    if (!location.href.includes("traitement/record")) return;
    if (localStorage.getItem("auth") !== "true") return;
    if (document.getElementById("status-panel")) return;

    // =========================
    // SOUMETTRE STATUT PRECEDENT (attente)
    // ET DEMARRER "traitement"
    // =========================
    const statusStart   = localStorage.getItem("status_start");
    const statusCurrent = localStorage.getItem("agent_status");

    if (statusStart && statusCurrent) {

        const end = Date.now();

        window.pyStatus({
            user:   localStorage.getItem("user") || "test",
            status: statusCurrent,
            start:  Number(statusStart),
            end:    Number(end)
        }).then(() => {
            console.log("✅ STATUT AVANT TRAITEMENT SOUMIS :", statusCurrent);
        }).catch(err => {
            console.log("❌ ERR SUBMIT AVANT TRAITEMENT :", err);
        });
    }

    // ── Démarrer "traitement" ──
    // on met le !localStorage.getItem pour eviter le changemetn de start recorde au reload
    if (!localStorage.getItem("start_record")) {
    localStorage.setItem("start_record", Date.now());
    }

   // si start_record existe déjà, on aligne status_start dessus
    if (localStorage.getItem("start_record")) {
        localStorage.setItem("status_start", localStorage.getItem("start_record"));
    } else {
        // sinon on initialise normalement
        localStorage.setItem("status_start", Date.now());
    }
    // localStorage.setItem("status_start", Date.now());
    localStorage.setItem("agent_status", "traitement");
    // localStorage.setItem("start_record", Date.now());

    const elCurrent = document.getElementById("current_status");
    if (elCurrent) elCurrent.innerText = "traitement";

    console.log("⏱ STATUT TRAITEMENT DÉMARRÉ");

    // =========================
    // PANEL
    // =========================
    const panel = document.createElement("div");
    panel.id = "status-panel";
    panel.style = `
        position:fixed; top:20px; right:20px;
        background:white; padding:15px; border-radius:10px;
        box-shadow:0 0 10px rgba(0,0,0,0.3); z-index:999999999;
    `;
    panel.innerHTML = `
        <h4>Status</h4>
        <label><input type="radio" name="status" value="Certifié"> Certifié</label><br>
        <label><input type="radio" name="status" value="Rejet"> Rejet</label><br>
        <label><input type="radio" name="status" value="P2P"> P2P</label><br><br>
        <button id="submit_btn">Valider la demande</button>
    `;
    document.body.appendChild(panel);

    const submitBtn = document.getElementById("submit_btn");

    submitBtn.onclick = async () => {
        try {
            submitBtn.style.display = "none";

            const start  = localStorage.getItem("start_record");
            const end    = Date.now();
            const status = document.querySelector('input[name="status"]:checked')?.value;

            if (!start || !status) {
                submitBtn.style.display = "block";
                return;
            }

            const xpathEquipeResponsable =
                '//*[@id="bloc-infotraitement"]//*[contains(text(), "Equipe Responsable")]/following-sibling::*';
            const xpathUtilisateurResponsable =
                '//*[@id="bloc-infotraitement"]//*[contains(text(), "Utilisateur Responsable")]/following-sibling::*';
            const xpathMsidn =
                '//*[@id="tmtErrorDisplayIdentiteClient"]/following-sibling::*//*[contains(text(), "MSISDN")]/following-sibling::*';
            const xpathtype_activite =
                '//*[@id="bloc-infotraitement"]//*[contains(text(), "Statut de traitement")]/following-sibling::*[1]';
            const xpathCreationDate =
                '//*[@id="bloc-infotraitement"]//*[contains(text(), "Date de création")]/following-sibling::*[1]';
            const xpathPiece =
                '//*[@id="tmtErrorDisplayIdentiteClient"]/following-sibling::*//*[contains(text(), "Pièce Originale/Copie")]/following-sibling::*//*[@selected="selected"]';

            let motifs = "none";
            try {
                const motifNodes = document.querySelectorAll(
                    '#recordAttachmentTable tr td:nth-child(8)'
                );
                motifs = Array.from(motifNodes)
                    .map(x => x.textContent.trim())
                    .filter(x => x !== "")[0] || "none";
            } catch(err) { motifs = "none"; }

            const equipeResponsable      = getTextContentByXpath(xpathEquipeResponsable);
            const utilisateurResponsable = getTextContentByXpath(xpathUtilisateurResponsable);
            const msidn                  = getTextContentByXpath(xpathMsidn);
            const type_activite       = getTextContentByXpath(xpathtype_activite);
            const date_creation           = getTextContentByXpath(xpathCreationDate);
            const pieceOriginaleCopie    = getTextContentByXpath(xpathPiece);

            console.log("EquipeResponsable =",     equipeResponsable);
            console.log("UtilisateurResponsable =", utilisateurResponsable);
            console.log("Msidn =",                  msidn);
            console.log("type_activite =",       type_activite);
            console.log("date_creation =",           date_creation);
            console.log("PieceoriginaleCopie =",    pieceOriginaleCopie);

            if (!date_creation) {
                console.log("❌ date_creation introuvable");
                alert("Date de création introuvable");
                submitBtn.style.display = "block";
                return;
            }

            // =========================
            // PAYLOAD TRAITEMENT
            // =========================
            const payload = {
                start:                  Number(start),
                end:                    Number(end),
                status:                 status,
                page:                   location.href,
                EquipeResponsable:      equipeResponsable,
                UtilisateurResponsable: utilisateurResponsable,
                Msidin:                 msidn,
                type_activite:          type_activite,
                date_creation:           date_creation,
                PieceoriginaleCopie:    pieceOriginaleCopie,
                motifs:                 motifs,
                user:                   localStorage.getItem("user") || "test"
            };

            console.log("📦 PAYLOAD =", payload);

            // ── Envoyer traitement ──
            await window.pyTraitement(payload);

            // =========================
            // SOUMETTRE STATUT "traitement"
            // =========================
            const statusStart = localStorage.getItem("status_start");

            if (statusStart) {
                await window.pyStatus({
                    user:   localStorage.getItem("user") || "test",
                    status: "traitement",
                    start:  Number(statusStart),
                    end:    Number(end)
                });
                console.log("✅ STATUT TRAITEMENT SOUMIS");
            }

            // =========================
            // RESET + DEMARRER "attente"
            // =========================
            localStorage.removeItem("start_record");
            localStorage.setItem("status_start", Date.now());
            localStorage.setItem("agent_status", "attente");

            console.log("⏱ STATUT ATTENTE DÉMARRÉ");

            // ── Redirection ──
            window.location.href =
                "https://www.telma.net/sentinel-v2/mvola-traitement";

        } catch(err) {
            console.log(err);
            submitBtn.style.display = "block";
        }
    };
}

function start() {
    if (!document.body) return setTimeout(start, 100);
    createTicketUI();
    setInterval(() => {
        manageSidebar();
        if (
            location.href.includes("traitement/record") &&
            !document.getElementById("status-panel")
        ) {
            createTicketUI();
        }
    }, 1000);
}

start();

})();
"""


# =========================
# 🔥 STATUS PLUGIN
# =========================
status_plugin = """
(() => {

function createStatusPanel() {

    if (location.href.includes("traitement/record")) return;
    if (location.href.includes("sentinel-v2/company"))              return;
    if (location.href.includes("sentinel-v2/login"))            return;
    if (location.href.includes("http://10.160.33.137:9000/login"))   return;
    if (location.href.includes("http://127.0.0.1:8000/login"))   return;
    if (location.href.includes("https://www.telma.net/sentinel-v2/mvola-common"))   return;
    
     
    if (
        location.href === "https://www.telma.net/sentinel-v2/login/" ||
        location.href === "https://www.telma.net/sentinel-v2/login"
    ) return;

    if (localStorage.getItem("auth") !== "true") return;
    if (document.getElementById("status-plugin"))  return;

    const panel = document.createElement("div");
    panel.id = "status-plugin";
    panel.style = `
        position:fixed; bottom:20px; right:20px; width:260px;
        background:white; border-radius:10px; padding:15px;
        z-index:999999999; box-shadow:0 0 10px rgba(0,0,0,0.3);
        font-size:13px; max-height:85vh; overflow:auto;
    `; 
    panel.innerHTML = `
          <h3 style="margin-top:0;text-align:center;">STATUS AGENT</h3>
    <select id="agent_status_select" style="width:100%;padding:6px;">
        <option value="attente">Attente</option>
        <option value="pause_management">Pause Management</option>
        <option value="pause_formation">Pause Formation</option>
        <option value="pause_oste">Pause Oste</option>
        <option value="pause_besoin">Pause Besoin</option>
        <option value="pause_15">Pause 15</option>
        <option value="pause_dej">Pause Dej</option>
        <option value="pause_sharing_time">Sharing Time</option>
        <option value="pause_DO">Pause DO</option>
        <option value="deconnexion">Déconnexion</option>
    </select><br><br>
    <button id="save_status_btn" style="width:100%;padding:8px;cursor:pointer;">
        Sauvegarder
    </button><br><br>
    <button id="exit_pause_btn" style="width:100%;padding:8px;cursor:pointer;background:#4CAF50;color:white;">
        Sortir de pause
    </button><br><br>
    <div id="status_info">
        <b>Status actuel :</b>
        <span id="current_status">attente</span><br><br>
        <b>Chrono :</b>
        <span id="status_chrono">0h 0m 0s</span>
    </div>
    `;
    document.body.appendChild(panel);

    // ── Auto start si rien en cours ──
    if (!localStorage.getItem("status_start")) {
        localStorage.setItem("status_start", Date.now());
        localStorage.setItem("agent_status", "attente");
        document.getElementById("current_status").innerText = "attente";
        console.log("⏱ STATUS AUTO START : attente");
    }

    // ── Restore affiché ──
    const saved = localStorage.getItem("agent_status");
    if (saved) document.getElementById("current_status").innerText = saved;

    // ── Chrono ──
    setInterval(() => {
        const start = localStorage.getItem("status_start");
        if (!start) return;
        const diff = Date.now() - parseInt(start);
        const sec  = Math.floor(diff / 1000) % 60;
        const min  = Math.floor(diff / 60000) % 60;
        const hour = Math.floor(diff / 3600000);
        const el   = document.getElementById("status_chrono");
        if (el) el.innerText = `${hour}h ${min}m ${sec}s`;
    }, 1000);

    // ── Bouton sauvegarder ──
    document.getElementById("save_status_btn").onclick = async () => {

    const value =
        document.getElementById("agent_status_select").value
        || localStorage.getItem("agent_status")
        || "attente";

    const start = localStorage.getItem("status_start");



    // ── Bouton "Sortir de pause" ──
        document.getElementById("exit_pause_btn").onclick = async () => {
            const start = localStorage.getItem("status_start");
            const end   = Date.now();

            // Envoi des anciennes données (pause terminée)
            await window.pyStatus({
                user:   localStorage.getItem("user") || "test",
                status: localStorage.getItem("agent_status") || "attente",
                start:  Number(start),
                end:    Number(end)
            });

            // Reset vers "attente"
            localStorage.setItem("status_start", Date.now());
            localStorage.setItem("agent_status", "attente");
            document.getElementById("current_status").innerText = "attente";
            document.getElementById("agent_status_select").value = "attente";

            console.log("🟢 SORTIE DE PAUSE -> attente");
        };

        // =========================
        // 🔴 DECONNEXION
        // =========================
        if (value === "deconnexion") {
            console.log("🔴 DECONNEXION");
            if (start) {
                await window.pyStatus({
                    user:   localStorage.getItem("user") || "test",
                    status: localStorage.getItem("agent_status") || "attente",
                    start:  Number(start),
                    end:    Date.now()
                });
            }
            await window.pyLogout();
            return;
        }

        // =========================
        // PREMIER DEMARRAGE
        // =========================
        if (!start) {
            localStorage.setItem("status_start", Date.now());
            localStorage.setItem("agent_status", value);
            document.getElementById("current_status").innerText = value;
            alert("Status démarré : " + value);
            return;
        }

        // =========================
        // SAVE NORMAL
        // =========================
        const end = Date.now();

        await window.pyStatus({
            user:   localStorage.getItem("user") || "test",
            status: localStorage.getItem("agent_status") || "attente",
            start:  Number(start),
            end:    Number(end)
        });

        localStorage.setItem("status_start", Date.now());
        localStorage.setItem("agent_status", value);
        document.getElementById("current_status").innerText = value;

        console.log("✅ STATUS SAUVEGARDÉ :", value);
    };
}

// =========================
// WATCH RETOUR LISTE
// =========================
function watchRetourListe() {
    setInterval(() => {
        if (
            !location.href.includes("record") &&
            localStorage.getItem("agent_status") === "traitement"
        ) {
            console.log("🟢 RETOUR LISTE -> ATTENTE");
            localStorage.setItem("agent_status", "attente");
            localStorage.setItem("status_start", Date.now());
            const el = document.getElementById("current_status");
            if (el) el.innerText = "attente";
        }
    }, 1000);
}

// =========================
// START
// =========================
function startStatusPlugin() {
    if (!document.body) return setTimeout(startStatusPlugin, 100);
    createStatusPanel();
    watchRetourListe();
    setInterval(() => {
        if (!document.getElementById("status-plugin")) {
            createStatusPanel();
        }
    }, 2000);
}

startStatusPlugin();

})();
"""


# =========================
# 🔥 LOGIN TRACKER
# =========================
login_tracker = """
(() => {

function runLoginTracker() {

    setInterval(async () => {

        const url = location.href;

        const isLoginPage =
            url === "https://www.telma.net/sentinel-v2/login/"  ||
            url === "https://www.telma.net/sentinel-v2/login"   ||
            url.includes("action=login:form");

        // ── START LOGIN ──
        if (isLoginPage && !localStorage.getItem("login_started")) {
            localStorage.setItem("login_started", "true");
            localStorage.setItem("login_start",   Date.now());
            localStorage.removeItem("sentinel-v2/company");
            console.log("🟢 LOGIN START");
        }

        // ── END LOGIN ──
        if (
            !isLoginPage &&
            localStorage.getItem("login_started") === "true" &&
            !localStorage.getItem("login_finished")
        ) {
            localStorage.setItem("login_finished", "true");

            const start = Number(localStorage.getItem("login_start"));
            const end   = Date.now();

            try {
                await window.pyStatus({
                    user:     localStorage.getItem("user") || "test",
                    status:   "login",
                    start:    start,
                    end:      end,
                    duration: end - start
                });
                console.log("✅ LOGIN INSERTED");
                localStorage.removeItem("login_started");
                localStorage.removeItem("login_start");
            } catch(err) {
                console.log("❌ LOGIN ERROR", err);
            }
        }

    }, 1000);
}

runLoginTracker();

})();
"""


# =========================
# 🔥 NAVIGATION TRACKER
# =========================
navigation_tracker = """
(() => {

function getAction(url) {
    try {
        return new URL(url).searchParams.get("action") || url;
    } catch(e) { return url; }
}

function watchUrlChange() {

    let lastUrl    = location.href;
    let lastAction = getAction(location.href);

    setInterval(async () => {

        const currentUrl    = location.href;
        const currentAction = getAction(currentUrl);

        if (currentUrl === lastUrl && currentAction === lastAction) return;

        console.log("🔄 NAVIGATION :", lastAction, "→", currentAction);

        // ── NE PAS soumettre si on QUITTE RecordTreatment
        // (déjà géré par le bouton Valider)
        // NE PAS soumettre si on ENTRE sur RecordTreatment
        // (géré par createTicketUI)
        const quittingRecord  = lastUrl.includes("traitement/record");
        const enteringRecord  = currentUrl.includes("traitement/record");

        if (!quittingRecord && !enteringRecord) {

            const start  = localStorage.getItem("status_start");
            const status = localStorage.getItem("agent_status");
            const user   = localStorage.getItem("user") || "test";

            if (start && status && localStorage.getItem("auth") === "true") {

                const end = Date.now();

                try {
                    await window.pyStatus({
                        user:   user,
                        status: status,
                        start:  Number(start),
                        end:    Number(end)
                    });
                    console.log("✅ NAV AUTO SUBMIT :", status);
                } catch(err) {
                    console.log("❌ NAV AUTO SUBMIT ERR :", err);
                }

                // ── Reset + attente ──
                localStorage.setItem("status_start", Date.now());
                localStorage.setItem("agent_status", "attente");

                const el = document.getElementById("current_status");
                if (el) el.innerText = "attente";
            }
        }

        lastUrl    = currentUrl;
        lastAction = currentAction;

    }, 500);
}

watchUrlChange();

})();
"""


# =========================
# 🚀 MAIN
# =========================

base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = os.path.join(base_path, "ms-playwright")

print("PLAYWRIGHT_BROWSERS_PATH =", os.environ["PLAYWRIGHT_BROWSERS_PATH"])
async def main():

    async with async_playwright() as p:

        browser = await p.chromium.launch(
        executable_path=os.path.join(
            os.environ["PLAYWRIGHT_BROWSERS_PATH"],
            "chromium-1228", "chrome-win64", "chrome.exe"
        ),
        headless=False
        )

        context = await browser.new_context(no_viewport=True)
        page    = await context.new_page()

        # =========================
        # LIMITER A 2 ONGLETS MAX
        # =========================
        async def limit_tabs():
            pages = context.pages
            if len(pages) > 2:
                last_page = pages[-1]
                print("❌ Trop d'onglets :", len(pages))
                await last_page.close()

        def on_new_page(new_page):
            asyncio.create_task(limit_tabs())

        context.on("page", on_new_page)

        # init_db()

        # =========================
        # LOGIN
        # =========================
        async def handle_login(user, password):
        # async def handle_login(user, password):
            # print("LOGIN :", user)
            # if check_user(user, password):
            #     insertion(user, password)
            #     await page.add_init_script(f"""
            #         window.localStorage.setItem("auth", "true");
            #         window.localStorage.setItem("user", "{user}");
            #     """)
            #     await page.goto(URL)
            #     print("✅ LOGIN OK")
            # else:
            #     print("❌ LOGIN FAIL")
            print("LOGIN :", user)

            async with httpx.AsyncClient() as client:
                resp = await client.post(LOGIN_FILE, json={"user": user, "password": password})
                data = resp.json()

            if data.get("status") == "ok":
                await page.add_init_script(f"""
                    window.localStorage.setItem("auth", "true");
                    window.localStorage.setItem("user", "{user}");
                """)
                await page.goto(URL)
                print("✅ LOGIN OK :", data["message"])
            else:
                print("❌ LOGIN FAIL :", data["message"])
            


        # =========================
        # TRAITEMENT
        # =========================
        # async def traitement(data):
        #     print("📦 DATA :", data)
        #     try:
        #         start         = data["start"]
        #         end           = data["end"]
        #         dt_start      = datetime.fromtimestamp(start / 1000)
        #         dt_end        = datetime.fromtimestamp(end / 1000)
        #         date_creation = datetime.strptime(
        #             data.get("date_creation").strip(),
        #             "%d/%m/%Y %H:%M:%S"
        #         )
        #         diff_hours = (dt_start - date_creation).total_seconds() / 3600

        #         SL_1h   = int(diff_hours <= 1)
        #         SL_12h  = int(diff_hours <= 12)
        #         SL_24h  = int(diff_hours <= 24)
        #         SL_36h  = int(diff_hours <= 36)
        #         SL_72h  = int(diff_hours <= 72)
        #         SL_720h = int(diff_hours <= 720)

        #         # =========================
        #         # 🟡 DATE Calendaite rgle 7ouverture (DATE2)
        #         # =========================
        #         # if dt_start.hour < 7:
        #         #     date2 = (dt_start.replace(day=dt_start.day - 1)).strftime("%Y-%m-%d")
        #         # else:
        #         #     date2 = dt_start.strftime("%Y-%m-%d")

        #         insertion_traitement(
        #             data.get("user", "test"),
        #             data.get("status"),
        #             data.get("page"),
        #             dt_start.strftime("%Y-%m-%d"),
        #             dt_start.strftime("%Y-%m-%d %H:%M:%S"),
        #             dt_end.strftime("%Y-%m-%d %H:%M:%S"),
        #             dt_start.strftime("%B"),

        #             dt_start.strftime("%A"),
        #             dt_start.strftime("%H"),
        #             str((end - start) // 1000),
        #             data.get("EquipeResponsable"),
        #             data.get("UtilisateurResponsable"),
        #             data.get("Msidin"),
        #             data.get("type_activite"),
        #             data.get("date_creation"),
        #             data.get("PieceoriginaleCopie"),
        #             data.get("motifs") or "none",
        #             SL_1h, SL_12h, SL_24h, SL_36h, SL_72h, SL_720h,
                    
        #         )
        #         print("✅ INSERTION TRAITEMENT OK")

        #     except Exception as e:
        #         print("❌ ERREUR TRAITEMENT :", e)


        # FASTAPI_URL = "http://127.0.0.1:8000/traitement"

        async def traitement(data):
            print("📦 DATA :", data)
            try:
                start         = data["start"]
                end           = data["end"]
                dt_start      = datetime.fromtimestamp(start / 1000)
                dt_end        = datetime.fromtimestamp(end / 1000)
                date_creation = datetime.strptime(
                    data.get("date_creation").strip(),
                    "%d/%m/%Y %H:%M:%S"
                )
                diff_hours = (dt_start - date_creation).total_seconds() / 3600

                # SLA flags
                SL_1h   = int(diff_hours <= 1)
                SL_12h  = int(diff_hours <= 12)
                SL_24h  = int(diff_hours <= 24)
                SL_36h  = int(diff_hours <= 36)
                SL_72h  = int(diff_hours <= 72)
                SL_720h = int(diff_hours <= 720)

                # Payload à envoyer au backend ajoute  les sl et tout au payload
                payload = {
                    **data,
                    "date_traitement": dt_start.strftime("%Y-%m-%d %H:%M:%S"),
                    "date_fin": dt_end.strftime("%Y-%m-%d %H:%M:%S"),
                    "SL_1h": SL_1h,
                    "SL_12h": SL_12h,
                    "SL_24h": SL_24h,
                    "SL_36h": SL_36h,
                    "SL_72h": SL_72h,
                    "SL_720h": SL_720h,
                }

                # 👉 Envoi au serveur FastAPI
                async with httpx.AsyncClient() as client:
                    resp = await client.post(TRAITEMENT_URL, json=payload)
                    print("Réponse serveur:", resp.json())

            except Exception as e:
                print("❌ ERREUR TRAITEMENT :", e)


        # =========================
        # STATUS
        # =========================

        # STATUT_DATA_URL = "http://127.0.0.1:8000/data_status"
        async def save_status(data):
            # print("📦 STATUS :", data)
            # try:
            #     start     = data["start"]
            #     end       = data["end"]
            #     dt_start  = datetime.fromtimestamp(start / 1000)
            #     dt_end    = datetime.fromtimestamp(end / 1000)
            #     duree_sec = (end - start) // 1000

                

            #     insertion_status(
            #         data.get("user", "test"),
            #         data.get("status"),
            #         dt_start.strftime("%Y-%m-%d"),
            #         dt_start.strftime("%Y-%m-%d %H:%M:%S"),
            #         dt_end.strftime("%Y-%m-%d %H:%M:%S"),
            #         f"{duree_sec}s",
            #         duree_sec
            #     )
            #     print("✅ INSERTION STATUS OK")

            # except Exception as e:
            #     print("❌ ERREUR STATUS :", e)

            print("📦 STATUS :", data)
            try:
                start     = data["start"]
                end       = data["end"]
                dt_start  = datetime.fromtimestamp(start / 1000)
                dt_end    = datetime.fromtimestamp(end / 1000)
                duree_sec = (end - start) // 1000

                # Payload à envoyer au backend
                payload = {
                    **data,
                    "date_status": dt_start.strftime("%Y-%m-%d %H:%M:%S"),
                    "date_fin": dt_end.strftime("%Y-%m-%d %H:%M:%S"),
                    "duree": f"{duree_sec}s",
                    "duree_sec": duree_sec,
                }

                # 👉 Envoi au serveur FastAPI
                async with httpx.AsyncClient() as client:
                    resp = await client.post(STATUT_DATA_URL, json=payload)
                    print("Réponse serveur:", resp.json())

            except Exception as e:
                print("❌ ERREUR STATUS :", e)

        # =========================
        # LOGOUT
        # =========================
        async def handle_logout():
            print("🔴 LOGOUT")
            try:
                await page.evaluate("""
                    () => {
                        localStorage.clear();
                        sessionStorage.clear();
                                    
                    }
                """)
            except Exception as e:
                print("❌ STORAGE CLEAR ERROR :", e)

            await page.goto("https://www.telma.net/sentinel-v2/logout")
            await page.goto(LOGIN_FILE)

        # =========================
        # EXPOSE FUNCTIONS
        # =========================
        await context.expose_function("pyLogin",      handle_login)
        await context.expose_function("pyTraitement", traitement)
        await context.expose_function("pyStatus",     save_status)
        await context.expose_function("pyLogout",     handle_logout)

        # =========================
        # INJECT SCRIPTS
        # =========================
        await context.add_init_script("window.__PY_READY__ = true;")
        await context.add_init_script(chrono_script)
        await context.add_init_script(pluggin)
        await context.add_init_script(status_plugin)
        await context.add_init_script(login_tracker)
        await context.add_init_script(navigation_tracker)

        # =========================
        # START
        # =========================
        await page.goto(URL)

        auth = await page.evaluate("""
            () => {
                try { return window.localStorage.getItem("auth"); }
                catch(e) { return null; }
            }
        """)

        if auth != "true":
            print("🔐 LOGIN REQUIRED")
            await page.goto(LOGIN_FILE)
        else:
            print("✅ ALREADY AUTHENTICATED")
            await page.goto(URL)

        # =========================
        # WATCH AUTH
        # =========================
        async def watch_auth():
            while True:
                await asyncio.sleep(2)
                try:
                    current_url = page.url
                    # //Si le login file le login est l'url actual alor on sautre les reste 
                    if LOGIN_FILE in current_url:
                        continue
                    auth = await page.evaluate("""
                        () => {
                            try { return localStorage.getItem("auth"); }
                            catch(e) { return null; }
                        }
                    """)
                    if auth != "true":
                        print("🔴 SESSION PERDUE")
                        await page.goto(LOGIN_FILE)
                except Exception as e:
                    print("❌ WATCH ERROR :", e)

        asyncio.create_task(watch_auth())

        await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())