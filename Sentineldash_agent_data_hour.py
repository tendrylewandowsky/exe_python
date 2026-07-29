import requests
from datetime import timedelta
import streamlit as st
import pandas as pd

API = "http://10.160.33.137:9000"

st.set_page_config(layout="wide")

st.title("📊 Phenix BO Certif  DATA  Hour")

# =========================
# FILTRES
# =========================

filters = requests.get(f"{API}/filters_data_hour").json()

user_options = filters.get("user", [])
status_options = filters.get("status", [])

col_left, col_right = st.columns([1,100])

with st.sidebar:

    st.markdown("""
    <h1 style="font-size:90px; text-align:center;">
       🤖 🖥️ 🪪 
    </h1>
    """, unsafe_allow_html=True)

    user = st.multiselect("User", user_options)
    status = st.multiselect("Status", status_options)

    start_date = st.date_input("Date début")
    end_date = st.date_input("Date fin")

    run = st.button("🔍 Charger")


# =========================
# PARAMS
# =========================

def get_params():
    return {
        "user": user if user else None,
        "status": status if status else None,
        "start_date": str(start_date),
        "end_date": str(end_date),
    }


# =========================
# API CALL
# =========================

def fetch_tcd(x_axis, y_axis):
    params = get_params()
    params["x_axis"] = x_axis
    params["y_axis"] = y_axis

    res = requests.get(f"{API}/tcd_data_hour", params=params)
    return pd.DataFrame(res.json())


# =========================
# FORMAT DURATION
# =========================

def sec_to_hms(seconds):
    if pd.isna(seconds):
        return "0:00:00"
    return str(timedelta(seconds=int(seconds)))


def format_df(df):
    df = df.copy()
    for col in df.columns:
        df[col] = df[col].apply(sec_to_hms)
    return df


# data login logout
def fetch_login_logout():
    params = get_params()

    res = requests.get(
        f"{API}/login_logout",
        params=params
    )

    return pd.DataFrame(res.json())


# =========================
# DASHBOARD
# =========================

with col_right:

    if run:

        # =====================
        # 📅 JOURNALIER (CSA)
        # =====================

        df_jour = fetch_tcd("user", "status")

        if not df_jour.empty:

            pivot_base = df_jour.pivot_table(
                index="x",
                columns="y",
                values="Durée",
                aggfunc="sum",
                fill_value=0
            )

            pivot_base["TOTAL"] = pivot_base.sum(axis=1)
            pivot_base.loc["TOTAL"] = pivot_base.sum()

            st.subheader("🌍 Visibilité Global CSA")
            st.dataframe(format_df(pivot_base), use_container_width=True)

        else:
            st.warning("Aucune donnée journalière")



        df_mois_status = fetch_tcd("status", "date_status")

        if not df_mois_status.empty:

            pivot_mois_status = df_mois_status.pivot_table(
                index="x",
                columns="y",
                values="Durée",
                aggfunc="sum",
                fill_value=0
            )

            pivot_mois_status["TOTAL"] = pivot_mois_status.sum(axis=1)
            pivot_mois_status.loc["TOTAL"] = pivot_mois_status.sum()

            st.subheader("📊 Visibilité Journalier ")
            st.dataframe(format_df(pivot_mois_status), use_container_width=True)

        else:
            st.warning("Aucune Visibilité Journalier")


        

        # =====================
        # 🪪 LOGIN / LOGOUT
        # =====================

        # df_login = fetch_login_logout()

        # if not df_login.empty:

        #     pivot_login = df_login.pivot_table(
        #         index="user",
        #         columns="date_status",
        #         values=[
        #             "debut_logue",
        #             "fin_logue"
        #         ],
        #         aggfunc="first"
        #     )

        #     # Date en premier niveau
        #     pivot_login = pivot_login.swaplevel(0, 1, axis=1)

        #     # Tri des colonnes
        #     pivot_login = pivot_login.sort_index(axis=1)

        #     # Renommage des sous-colonnes
        #     pivot_login.columns = pd.MultiIndex.from_tuples([
        #         (
        #             date,
        #             "Début" if champ == "debut_logue" else "Fin"
        #         )
        #         for date, champ in pivot_login.columns
        #     ])

        #     st.subheader("🪪 Login / Logout")

        #     st.dataframe(
        #         pivot_login,
        #         use_container_width=True
        #     )

        # else:
        #     st.warning("Aucune donnée Login / Logout")



                

        