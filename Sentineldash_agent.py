import requests
import streamlit as st
import pandas as pd

API = "http://10.160.33.137:9000"

st.set_page_config(layout="wide")
st.title("📊  Phenix BO  traitement agent")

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
    🪪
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

        df_jour = fetch_tcd("user", "date_traitement","date_traitement")

        # if not df_jour.empty:

        #     # =========================
        #     # KPI BASE (traite + DMT)
        #     # =========================
        #     pivot_base = df_jour.pivot_table(
        #         index="x",
               
        #         values=["traite", "DMT"],
        #         aggfunc="sum",
        #         fill_value=0
        #     )





            # =========================
            # SL EN NOMBRE
            # =========================
            # pivot_sl_nb = df_jour.pivot_table(
            #     index="x",
            #     columns="y",
            #     values=[
            #         "sl_1h",
            #         "sl_12h",
            #         "sl_24h",
            #         "sl_36h",
            #         "sl_72h",
            #         "sl_720h"
            #     ],
            #     aggfunc="sum",
            #     fill_value=0
            # )

            # =========================
            #📊 SL EN %
            # =========================
            # pivot_sl_pct = df_jour.pivot_table(
            #     index="x",
            #     columns="y",
            #     values=[
            #         "pct_sl_1h",
            #         "pct_sl_12h",
            #         "pct_sl_24h",
            #         "pct_sl_36h",
            #         "pct_sl_72h",
            #         "pct_sl_720h"
            #     ],
            #     aggfunc="mean",
            #     fill_value=0
            # )

            # =========================
            # TOTALS (optionnel)
            # =========================
            # pivot_base["TOTAL"] = pivot_base.sum(axis=1)
            # pivot_sl_nb["TOTAL"] = pivot_sl_nb.sum(axis=1)
            # pivot_sl_pct["TOTAL"] = pivot_sl_pct.mean(axis=1)

            # =========================
            # AFFICHAGE
            # =========================

            # st.subheader("📊 Visibilité Global CSA")
            # st.dataframe(pivot_base, use_container_width=True)

            # st.subheader("⏱️ SLA - NOMBRE")
            # st.dataframe(pivot_sl_nb, use_container_width=True)

            # st.subheader("📈 SLA - POURCENTAGE")
            # st.dataframe(pivot_sl_pct, use_container_width=True)

        # else:
        #     st.warning("Aucune donnée journalière")

        # =====================
        # 📆 MENSUEL (USER)
        # =====================

        df_mois_user = fetch_tcd("user", "mois","mois")

        if not df_mois_user.empty:

            pivot_mois_user = df_mois_user.pivot_table(
                index="x",
                columns="y",
                values="traite",
                aggfunc="sum",
                fill_value=0
            )

            pivot_mois_user["TOTAL"] = pivot_mois_user.sum(axis=1)
            pivot_mois_user.loc["TOTAL"] = pivot_mois_user.sum()

            st.subheader("📆 Visibilité Mensuel (User)")
            st.dataframe(pivot_mois_user, use_container_width=True)

        else:
            st.warning("Aucune donnée mensuelle user")

        # =====================
        # 📊 MENSUEL (STATUS)
        # =====================

        df_mois_status = fetch_tcd("user", "date_traitement","date_traitement")

        if not df_mois_status.empty:

            pivot_mois_status = df_mois_status.pivot_table(
                index="x",
                columns="y",
                values="traite",
                aggfunc="sum",
                fill_value=0
            )

            pivot_mois_status["TOTAL"] = pivot_mois_status.sum(axis=1)
            pivot_mois_status.loc["TOTAL"] = pivot_mois_status.sum()

            st.subheader("📊 Visibilité Journalier (CSA)")
            st.dataframe(pivot_mois_status, use_container_width=True)

        else:
            st.warning("Aucune donnée mensuelle status")


        


        # =====================
        # 📅 JOURNALIER
        # =====================

        df_jour = fetch_tcd("user", "date_traitement", "date_traitement")

        if not df_jour.empty:

            pivot_sl_nb = df_jour.pivot_table(
                index="x",
                values=[
                    "traite",
                    "Durée",
                    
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
                
            ]

           

            # =========================
            # DMT (par ligne)
            # =========================
            pivot_sl_nb["DMT"] = (
                pivot_sl_nb["Durée"] / pivot_sl_nb["traite"].replace(0, pd.NA)
            )

          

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
           

            # =========================
            # FORMAT % POUR AFFICHAGE
            # =========================
            display_df = pivot_sl_nb.copy()

            
            display_df["DMT"] = display_df["DMT"].map(
                lambda x: f"{x:.2f}" if pd.notna(x) else "0.00"
            )

            # =========================
            # AFFICHAGE
            # =========================
            st.subheader("⏱️ Traitement + DMT ")

            st.dataframe(display_df, use_container_width=True)

        else:
            st.warning("Aucune donnée journalière")

