import requests
import streamlit as st
import pandas as pd
from st_aggrid import AgGrid, GridOptionsBuilder, JsCode
from fastapi.middleware.cors import CORSMiddleware


API = "http://10.160.33.137:9000"

# 🔥 autoriser HTML (important)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

st.set_page_config(layout="wide")
st.title("📊 Phenix BO Certif")

# =========================
# FILTRES
# =========================

filters = requests.get(f"{API}/filters").json()

status_options = filters.get("status", [])
equipe_options = filters.get("equipe", [])
user_options = filters.get("user", [])
motifs_options = filters.get("motifs", [])
activite_options = filters.get("activite", [])

col_left, col_right = st.columns([1, 4])

with col_left:

    st.markdown("""
    <h1 style="font-size:90px; text-align:center;">
        🎛️ 🕹️
    </h1>
    """, unsafe_allow_html=True)

    status = st.multiselect("Status", status_options)
    equipe = st.multiselect("Equipe", equipe_options)
    user = st.multiselect("User", user_options)
    motifs = st.multiselect("Motifs", motifs_options)
    activite = st.multiselect("Activité", activite_options)

    start_date = st.date_input("Date début")
    end_date = st.date_input("Date fin")

    run = st.button("🔍 Charger")

# =========================
# PARAMS
# =========================

def get_params():
    return {
        "status": status if status else None,
        "equipe": equipe if equipe else None,
        "user": user if user else None,
        "motifs": motifs if motifs else None,
        "activite": activite if activite else None,
        "start_date": str(start_date),
        "end_date": str(end_date),
    }

# =========================
# API CALL HELPER
# =========================

def fetch_tcd(x_axis, y_axis,z_axis):
    params = get_params()
    params["x_axis"] = x_axis
    params["y_axis"] = y_axis
    params["z_axis"] = z_axis

    res = requests.get(f"{API}/tcd", params=params)
    return pd.DataFrame(res.json())

# =========================
# DASHBOARD
# =========================

with col_right:

    if run:

        # =====================
        # 📅 JOURNALIER
        # =====================

        df_jour = fetch_tcd("date_traitement", "date_traitement", "date_traitement")

        if not df_jour.empty:

            pivot_sl_nb = df_jour.pivot_table(
                index="x",
                values=[
                    "traite",
                    "Durée",
                    "sl_1h",
                    "sl_12h",
                    "sl_24h",
                    "sl_36h",
                    "sl_72h",
                    "sl_720h"
                ],
                aggfunc="sum",
                fill_value=0
            )

            # =========================
            # BASE COLS
            # =========================
            base_cols = [
                "traite",
                "Durée",
                "sl_1h",
                "sl_12h",
                "sl_24h",
                "sl_36h",
                "sl_72h",
                "sl_720h"
            ]

            sla_cols = ["sl_1h","sl_12h","sl_24h","sl_36h","sl_72h","sl_720h"]

            # =========================
            # DMT (par ligne)
            # =========================
            pivot_sl_nb["DMT"] = (
                pivot_sl_nb["Durée"] / pivot_sl_nb["traite"].replace(0, pd.NA)
            )

            # =========================
            # SLA % (par ligne)
            # =========================
            for col in sla_cols:
                pivot_sl_nb[col + "_pct"] = (
                    pivot_sl_nb[col] / pivot_sl_nb["traite"].replace(0, pd.NA)
                ) * 100

            # =========================
            # TOTAL ROW (BASE ONLY)
            # =========================
            pivot_sl_nb.loc["TOTAL"] = pivot_sl_nb[base_cols].sum()

            # =========================
            # DMT TOTAL (recalcul propre)
            # =========================
            pivot_sl_nb.loc["TOTAL", "DMT"] = (
                pivot_sl_nb.loc["TOTAL", "Durée"] /
                pivot_sl_nb.loc["TOTAL", "traite"]
            )

            # =========================
            # SLA % TOTAL (recalcul propre)
            # =========================
            for col in sla_cols:
                pivot_sl_nb.loc["TOTAL", col + "_pct"] = (
                    pivot_sl_nb.loc["TOTAL", col] /
                    pivot_sl_nb.loc["TOTAL", "traite"]
                ) * 100

            # =========================
            # FORMAT % POUR AFFICHAGE
            # =========================
            display_df = pivot_sl_nb.copy()

            for col in sla_cols:
                display_df[col + "_pct"] = display_df[col + "_pct"].map(
                    lambda x: f"{x:.2f} %" if pd.notna(x) else "0.00 %"
                )

            display_df["DMT"] = display_df["DMT"].map(
                lambda x: f"{x:.2f}" if pd.notna(x) else "0.00"
            )

            # =========================
            # AFFICHAGE
            # =========================
            st.subheader("⏱️ SLA + DMT (Journalier)")

            st.dataframe(display_df, use_container_width=True)

        else:
            st.warning("Aucune donnée journalière")



        # =====================
        # 📆 MENSUEL (Global)
        # =====================

        df_mois_user = fetch_tcd("mois", "mois", "date_traitement")

        if not df_mois_user.empty:

            pivot_mois_user = df_mois_user.pivot_table(
                index="x",
                values=[
                    "traite",
                    "Durée",
                    "sl_1h",
                    "sl_12h",
                    "sl_24h",
                    "sl_36h",
                    "sl_72h",
                    "sl_720h"
                ],
                aggfunc="sum",
                fill_value=0
            )

            # =========================
            # SLA COLS
            # =========================
            sla_cols = ["sl_1h","sl_12h","sl_24h","sl_36h","sl_72h","sl_720h"]

            # =========================
            # TOTAL ROW (SAFE)
            # =========================
            pivot_mois_user.loc["TOTAL"] = pivot_mois_user.sum(numeric_only=True)

            # =========================
            # SAFE TOTAL VALUES
            # =========================
            traite_total = pivot_mois_user.loc["TOTAL", "traite"]
            duree_total = pivot_mois_user.loc["TOTAL", "Durée"]

            # =========================
            # DMT TOTAL
            # =========================
            pivot_mois_user.loc["TOTAL", "DMT"] = (
                duree_total / traite_total if traite_total != 0 else 0
            )

            # =========================
            # SLA % (TOTAL + ROWS)
            # =========================
            for col in sla_cols:
                if col in pivot_mois_user.columns:

                    # SLA % par ligne
                    pivot_mois_user[col + "_pct"] = (
                        pivot_mois_user[col] / pivot_mois_user["traite"].replace(0, pd.NA)
                    ) * 100

                    # SLA % TOTAL
                    pivot_mois_user.loc["TOTAL", col + "_pct"] = (
                        (pivot_mois_user.loc["TOTAL", col] / traite_total) * 100
                        if traite_total != 0 else 0
                    )

            # =========================
            # FORMAT AFFICHAGE
            # =========================
            display_df = pivot_mois_user.copy()

            for col in sla_cols:
                pct_col = col + "_pct"
                if pct_col in display_df.columns:
                    display_df[pct_col] = display_df[pct_col].map(
                        lambda x: f"{x:.2f} %" if pd.notna(x) else "0.00 %"
                    )

            if "DMT" in display_df.columns:
                display_df["DMT"] = display_df["DMT"].map(
                    lambda x: f"{x:.2f}" if pd.notna(x) else "0.00"
                )

            # =========================
            # AFFICHAGE
            # =========================
            st.subheader("📆 Visibilité Mensuelle (Global)")
            st.dataframe(display_df, use_container_width=True)

        else:
            st.warning("Aucune donnée mensuelle user")





        # =====================
        # 📊 MENSUEL (STATUS)
        # =====================

        df_mois_status = fetch_tcd("status", "motifs","mois")

        if not df_mois_status.empty:

            pivot_mois_status = df_mois_status.pivot_table(
                index=["x", "y"],
                columns="z",
                values="traite",
                aggfunc="sum",
                fill_value=0
            )

            # ── Plus besoin de pd.concat — TOTAL vient du SQL ──
            pivot_mois_status = pivot_mois_status.reset_index()
            pivot_mois_status.columns.name = None
            pivot_mois_status = pivot_mois_status.rename(columns={
                "x": "Status",
                "y": "Motifs"
            })


            df = pivot_mois_status.copy()

            numeric_cols = df.select_dtypes("number").columns

            # horizontal
            df["TOTAL"] = df[numeric_cols].sum(axis=1)

            # vertical
            total_row = df[numeric_cols].sum()
            total_row["Status"] = "TOTAL"
            total_row["Motifs"] = ""
            total_row["TOTAL"] = total_row[numeric_cols].sum()

            df = pd.concat([df, pd.DataFrame([total_row])], ignore_index=True)

            pivot_mois_status = df


            

            st.subheader("📊 Visibilité Mensuelle (Status)")
            st.dataframe(pivot_mois_status, use_container_width=True)

        else:
            st.warning("Aucune donnée mensuelle status")