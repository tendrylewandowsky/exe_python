from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from PhoenixSentinel import main
import asyncio
import Request
from typing import List, Optional
import db_status
import db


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
def login():
     return FileResponse("sentinel_login.html")

@app.post("/loginget")
async def login(request: Request):
    data = await request.json()
    user = data.get("user")
    password = data.get("password")

    if check_user(user, password):
        insertion(user, password)
        return {"status": "ok", "message": "Login success"}
    else:
        return {"status": "fail", "message": "Invalid credentials"}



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