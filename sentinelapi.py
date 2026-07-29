from datetime import datetime

from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from PhoenixSentinel import main
import asyncio
from typing import List, Optional
import db_status
import db
from db import (
    
    check_user,
    insertion,
    insertion_traitement,
    insertion_status,
)


app = FastAPI()

# 🔥 autoriser HTML (important)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🟢 TEST API
@app.post("/run_phoenix")
async def run_phoenix():

    await main()

    return {"status": "OK"}


@app.get("/login")
def login_page():
     return FileResponse("sentinel_login.html")

@app.post("/login")
async def login_action(request: Request):
    data = await request.json()
    user = data.get("user")
    password = data.get("password")
    # init_db();

    if check_user(user, password):
        insertion(user, password)
        return {"status": "ok", "message": "Login success"}
    else:
        return {"status": "fail", "message": "Invalid credentials"}
    


@app.post("/traitement")
async def traitement_action(request: Request):
    data = await request.json()
    try:
        insertion_traitement(
            data.get("user", "test"),
            data.get("status"),
            data.get("page"),
            datetime.strptime(data.get("date_traitement"), "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d"),
            datetime.strptime(data.get("date_traitement"), "%Y-%m-%d %H:%M:%S"),
            data.get("date_fin"),
            datetime.strptime(data.get("date_traitement"), "%Y-%m-%d %H:%M:%S").strftime("%B"),
            datetime.strptime(data.get("date_traitement"), "%Y-%m-%d %H:%M:%S").strftime("%A"),
            datetime.strptime(data.get("date_traitement"), "%Y-%m-%d %H:%M:%S").strftime("%H"),
            str((int(data["end"]) - int(data["start"])) // 1000),
            data.get("EquipeResponsable"),
            data.get("UtilisateurResponsable"),
            data.get("Msidin"),
            data.get("type_activite"),
            data.get("date_creation"),
            data.get("PieceoriginaleCopie"),
            data.get("motifs") or "none",
            data.get("SL_1h"),
            data.get("SL_12h"),
            data.get("SL_24h"),
            data.get("SL_36h"),
            data.get("SL_72h"),
            data.get("SL_720h"),
        )
        return {"status": "ok", "message": "Traitement inséré"}
    except Exception as e:
        return {"status": "fail", "message": f"Erreur traitement: {e}"}



@app.post("/status_data")
async def status_action(request: Request):
    data = await request.json()
    try:
        insertion_status(
            data.get("user", "test"),
            data.get("status"),
            datetime.strptime(data.get("date_status"), "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d"),
            data.get("date_status"),
            data.get("date_fin"),
            data.get("duree"),
            data.get("duree_sec"),
        )
        return {"status": "ok", "message": "Status inséré"}
    except Exception as e:
        return {"status": "fail", "message": f"Erreur status: {e}"}




# =========================
# 🔥 ENDPOINT DATA (DASHBOARD)
# =========================


@app.get("/filters")
def filters():

    return db.get_filters()


@app.get("/filters_data_hour")
def filters():

    return db_status.get_filters()


# =========================
# 🔥 DATA (TOUS FILTRES)
# =========================
@app.get("/data")
def data(
    status: Optional[List[str]] = Query(None),
    equipe: Optional[List[str]] = Query(None),
    user: Optional[List[str]] = Query(None),
    motifs: Optional[List[str]] = Query(None),
    activite: Optional[List[str]] = Query(None),
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):

    result = db.get_data_(
    status_list=status,
    equipe_list=equipe,
    user_list=user,
    motifs_list=motifs,
    activite_list=activite,
    start_date=start_date,
    end_date=end_date
    )

    return {
        "count": len(result),
        "data": result
    }


@app.get("/tcd")
def tcd(
    x_axis: str,
    y_axis: str,
    z_axis: str,
    status: Optional[List[str]] = Query(None),
    equipe: Optional[List[str]] = Query(None),
    user: Optional[List[str]] = Query(None),
    motifs: Optional[List[str]] = Query(None),
    activite: Optional[List[str]] = Query(None),
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    return db.get_tcd(
        x_axis=x_axis,
        y_axis=y_axis,
        z_axis=z_axis,
        status_list=status,
        equipe_list=equipe,
        user_list=user,
        motifs_list=motifs,
        activite_list=activite,
        start_date=start_date,
        end_date=end_date
    )



@app.get("/tcd_data_hour")
def tcd_data_hour(
    x_axis: str,
    y_axis: str,
    status:Optional[List[str]] = Query(None),
    user: Optional[List[str]] = Query(None),
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    return db_status.get_tcd(
        x_axis=x_axis,
        y_axis=y_axis,
        status_list=status,
        user_list=user,
        start_date=start_date,
        end_date=end_date
    )



@app.get("/login_logout")
def login_logout(
    user: Optional[List[str]] = Query(None),
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    return db_status.get_login_logout(
        user_list=user,
        start_date=start_date,
        end_date=end_date
    )