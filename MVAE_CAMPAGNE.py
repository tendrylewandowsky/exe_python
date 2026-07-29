# ================================
# 📦 IMPORTS
# ================================
import streamlit as st
import pandas as pd

# ================================
# ⚙️ CONFIG
# ================================
st.set_page_config(page_title="MVOLA-AE-DAILY", layout="wide")


# ================================
# 🎨 STYLE
# ================================
st.markdown("""
<style>

h1 { font-size: 28px !important; }

.filter-box{
    border:1px solid #dcdcdc;
    padding:10px;
    border-radius:10px;
    background:lightblue;
    margin-bottom:10px;
}

.filter-title{
    font-size:14px;
    font-weight:bold;
    margin-bottom:5px;
}

.stMultiSelect div[data-baseweb="select"]{
    min-height:35px;
    font-size:11px;
}

.stButton button{
    width:100%;
    height:32px;
    font-size:11px;
}

[data-testid="stDataFrame"]{
    font-size:12px;
}

</style>
""", unsafe_allow_html=True)

st.title("📊 Dashboard - Mvola")

# ================================
# 📂 LOAD DATA
# ================================
path = r"D:\Utilisateurs\tendrinomena1\OneDrive - Axian Group\Fichiers de Soava Mahary Rakotomanana - Flashprod\base_mvola_2026_2026.csv"

@st.cache_data
def load_data():
    return pd.read_csv(path, sep="\t", encoding="utf-8", encoding_errors="ignore")

df = load_data()



liste_colonnes = df.columns.tolist()

st.subheader("📊 Liste des colonnes du dataset")

for col in liste_colonnes:
    st.write(col)

# ================================
# 🧹 CLEAN NUMERIC
# ================================
num_cols = [
    "reit_24h",
    "reit_semaine",
    "prev_file_ponderee",
    "recu",
    "traite",
    "traite_sl",
    "duree_appel",
    "duree_post_travail_agent",
        "r_Appel bis",
    "r_Appel entrant",
    "r_Appel manuel",
    "r_Appel sortant",
    "r_Attente",
    "r_Attente d'appels",
    "r_Aucun contexte dÃ©marrÃ©",
    "r_Brief",
    "r_Calibrage",
    "r_Consultation",
    "r_DÃ©briefe aprÃ¨s paralleling",
    "r_E-Mail",
    "r_En attente",
    "r_Formation",
    "r_Individual Coaching",
    "r_Mode recherche",
    "r_NumÃ©rotation",
    "r_Ostie",
    "r_Pause",
    "r_Point avec le DO",
    "r_Post-travail",
    "r_Preview",
    "r_Rappel",
    "r_Sharing time",
    "r_Sonnerie",
    "r_Supervision",
    "r_Traitement BO",

    "heures_pause",
    "heures_management",
    "heures_traitement",
    "heures_loguees",
    "heures_formation"
]

for col in num_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).str.replace(",", ".")
        df[col] = pd.to_numeric(df[col], errors="coerce")

# ================================
# 📌 SEGMENTS (FILTRES)
# ================================
def create_filter(df, col, title):

    options = df[col].dropna().unique().tolist()
    key = f"{col}_widget"

    if key not in st.session_state:
        st.session_state[key] = options

    def clear():
        st.session_state[key] = []

    def all():
        st.session_state[key] = options

    st.markdown(f"<div class='filter-box'><b>{title}</b></div>", unsafe_allow_html=True)

    st.multiselect("", options, key=key)

    c1, c2 = st.columns(2)

    with c1:
        st.button("🧹 Effacer", on_click=clear, key=f"clear_{col}")

    with c2:
        st.button("✅ Tout", on_click=all, key=f"all_{col}")

# ================================
# 🎛️ FILTRES UI
# ================================
filters = [
    "sous_campagne",
    "nom_agent",
    "date_appel",
    "mois",
    "semaine",
    "regroupement_qualif",
    "concat_typo"
]

cols_ui = st.columns(7)

for col_ui, f in zip(cols_ui, filters):
    with col_ui:
        create_filter(df, f, f)

# ================================
# 📊 FILTRAGE
# ================================
df_filtered = df.copy()

for col in filters:
    key = f"{col}_widget"
    if key in st.session_state and st.session_state[key]:
        df_filtered = df_filtered[
            df_filtered[col].isin(st.session_state[key])
        ]

# ================================
# 🕒 FORMAT TIME
# ================================
def format_hhmmss(x):
    if pd.isna(x):
        return "00:00:00"
    x = int(x)
    return f"{x//3600:02d}:{(x%3600)//60:02d}:{x%60:02d}"

# ================================
# 🚀 TCD FUNCTION
# ================================
def tcd(ligne, colonnes_sum, colonnes_display=None, rename_cols=None):

    st.subheader("🚀 Vision Globale")

    pivot = df_filtered.pivot_table(
        index=ligne,
        values=colonnes_sum,
        aggfunc="sum"
    ).reset_index()

    # ================= KPI =================
    pivot["TRP"] = (pivot["recu"] / pivot["prev_file_ponderee"]) * 100
    pivot["QS"] = (pivot["traite"] / pivot["recu"]) * 100
    pivot["%SL"] = (pivot["traite_sl"] / pivot["traite"]) * 100
    pivot["ACW"] = (pivot["duree_post_travail_agent"] / pivot["traite"])
    pivot["DMT"] = ((pivot["duree_post_travail_agent"]+pivot["duree_appel"]) / pivot["traite"])
    pivot["MEA"] = (pivot["r_En attente"] / pivot["traite"])
    pivot["%Reit_24h"] = (pivot["reit_24h"] / pivot["traite"]) * 100
    pivot["%Reit_semaine"] = (pivot["reit_semaine"] / pivot["traite"]) * 100
    pivot["%FCR"] = (pivot["traite"] - pivot["reit_24h"])/pivot["traite"] * 100
    pivot["Heure de prod"] = (pivot["heures_loguees"] -(pivot["heures_management"]+pivot["heures_pause"]+pivot["heures_formation"]))
    pivot["Heure productive"] =pivot["Heure de prod"]-pivot["r_Attente"]
    pivot["Taux de dispo"] = pivot["r_Attente"]/pivot["heures_loguees"] * 100
    pivot["Taux d'occupation"] =  100 - pivot["Taux de dispo"] 
    pivot["Taux de production"] =  pivot["Heure productive"]/pivot["heures_loguees"]* 100
    pivot["%Appel_moins_10s"]=pivot["appel_moins_10s"]/pivot["traite"]
    pivot["%Appel_moins_50s"]=pivot["appel_moins_50s"]/pivot["traite"]
    pivot = pivot.fillna(0)

    # ================= TOTAL =================
    total = {}
    total[ligne[0]] = "TOTAL"

    for col in colonnes_sum:
        total[col] = pivot[col].sum()

    total["TRP"] = (total["recu"] / total["prev_file_ponderee"]) * 100
    total["QS"] = (total["traite"] / total["recu"]) * 100
    total["%SL"] = (total["traite_sl"] / total["traite"]) * 100
    total["ACW"]=total["duree_post_travail_agent"]/total["traite"]
    total["MEA"]=total["r_En attente"]/total["traite"]
    total["DMT"] = ((total["duree_post_travail_agent"]+total["duree_appel"]) / total["traite"])
    total["%Appel_moins_10s"]=total["appel_moins_10s"]/total["traite"]* 100
    total["%Appel_moins_50s"]=total["appel_moins_50s"]/total["traite"]* 100
    total["%Reit_24h"] = (total["reit_24h"] / total["traite"]) * 100
    total["%Reit_semaine"] = (total["reit_semaine"] / total["traite"]) * 100
    total["%FCR"] = total["%Reit_24h"]-1
    total["Heure de prod"] =  total["heures_loguees"] -(total["heures_management"]+total["heures_pause"]+total["heures_formation"])
    total["Heure productive"] =total["Heure de prod"]-total["r_Attente"]
    total["Taux de dispo"] = total["r_Attente"]/total["heures_loguees"] * 100
    total["Taux d'occupation"] = 100- total["Taux de dispo"]
    total["Taux de production"] =  total["Heure productive"]/total["heures_loguees"]* 100

    pivot.loc[len(pivot)] = total

    # ================= FORMAT % =================
    for col in ["TRP", "QS", "%SL","%Reit_24h","%Reit_semaine","%FCR","%Appel_moins_10s","Taux d'occupation","Taux de production" ,"%Appel_moins_50s","Taux de dispo"
    ]:
       
        pivot[col] = pivot[col].apply(lambda x: f"{x:.2f}%")

   


    # ================= FORMAT TIME =================
    for col in ["duree_appel",
    "duree_post_travail_agent",
    "ACW",
    "DMT","MEA",

    "r_Appel bis",
    "r_Appel entrant",
    "r_Appel manuel",
    "r_Appel sortant",
    "r_Attente",
    "r_Attente d'appels",
    "r_Aucun contexte dÃ©marrÃ©",
    "r_Brief",
    "r_Calibrage",
    "r_Consultation",
    "r_DÃ©briefe aprÃ¨s paralleling",
    "r_E-Mail",
    "r_En attente",
    "r_Formation",
    "r_Individual Coaching",
    "r_Mode recherche",
    "r_NumÃ©rotation",
    "r_Ostie",
    "r_Pause",
    "r_Point avec le DO",
    "r_Post-travail",
    "r_Preview",
    "r_Rappel",
    "r_Sharing time",
    "r_Sonnerie",
    "r_Supervision",
    "r_Traitement BO",

    "heures_pause",
    "heures_management",
    "heures_traitement",
    "heures_loguees",
    "heures_formation"]:
        if col in pivot.columns:
            pivot[col] = pivot[col].apply(format_hhmmss)

    # ================= DISPLAY =================
    if colonnes_display is None:
        colonnes_display = pivot.columns.tolist()

    if rename_cols is None:
        rename_cols = {}

    



    df_display = pivot[colonnes_display].copy()


        # transformaion de l'id agent car c'est du type text 
    if "id_agent_1" in df_display.columns:

        df_display["id_agent_1"] = (
            df_display["id_agent_1"]
            .astype(str)
            .str.replace(",0", "", regex=False)
            .str.replace(".0", "", regex=False)
        ) 

    # TRANSFORMATION DES CHIFFRE EN ENTIER sans virguel 
    for col in [
    "prev_file_ponderee",
    "recu",
    "traite",
    "traite_sl",
    "reit_24h",
    "reit_semaine"
    
     ]:
        

        if col in df_display.columns:

            df_display[col] = (
                pd.to_numeric(df_display[col], errors="coerce")
                .fillna(0)
                .round(0)
                .astype(int)
            )


  
    df_display = df_display.rename(columns=rename_cols)


    st.dataframe(df_display, use_container_width=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

# ================================
# 📊 TCD EXECUTION
# ================================
tcd(

    ligne=["date_appel"],

    colonnes_sum=[
        "prev_file_ponderee",
        "reit_24h",
        "reit_semaine",
        "appel_moins_10s",
        "appel_moins_50s",
        "recu",
        "traite",
        "traite_sl",
        "duree_appel",
        "duree_post_travail_agent",
            "r_En attente",
            "heures_pause",
         "heures_management",
       "heures_traitement",
         "heures_loguees",
       "heures_formation",
       "r_Attente",
    ],

    colonnes_display=[

       
       "reit_semaine",
        "prev_file_ponderee",
        "recu",
        "traite",
        "TRP",
        "QS",
        "%SL",
        "duree_appel",
        "DMT",
        "ACW",
       
        "%Reit_24h","%Reit_semaine",
        "%FCR",
        "MEA",
            "r_En attente",
            "heures_pause",
         "heures_management",
       "heures_traitement",
         "heures_loguees",
       "heures_formation",
       "r_Attente",
    ],



    rename_cols={
        "date_appel": "📅 Date",
        "recu": "📥 Reçu",
        "traite": "⏱ Traité",
        "TRP": "📊 TRP",
        "QS": "📈 QS",
        "%SL": "🎯 %SL",
        "DMT": "📞 DMT",
        "ACW": "⌛ ACW",
        
    }
)


tcd(

    ligne=["sous_campagne"],

    colonnes_sum=[

        "prev_file_ponderee",
          "reit_24h",
       "reit_semaine",
        "appel_moins_10s",

        "appel_moins_50s",

        "recu",
        "traite",
        "traite_sl",
        "duree_appel",
        "duree_post_travail_agent",
            "r_En attente",
            "heures_pause",
         "heures_management",
       "heures_traitement",
         "heures_loguees",
       "heures_formation",
       "r_Attente",
        
    ],

    colonnes_display=[
        "sous_campagne",
         "prev_file_ponderee",
        "recu",
        "traite",
         "%Appel_moins_10s",
         "%Appel_moins_50s",
        "TRP",
        "QS",
        "%SL",
        "duree_appel",
        "DMT",
        "ACW",
        "MEA"
        

    ],

    rename_cols={
        "sous_campagne": "📅 sous_campagne",
         "prev_file_ponderee":"Prévision",
        "recu": "📥 Reçu",
        "traite": "⏱ Traité",
        "TRP": "📊 TRP",
        "QS": "📈 QS",
        "%SL": "🎯 %SL",
        "DMT": "📞 DMT",
        "ACW": "⌛ ACW"
    }
)

tcd(

    ligne=["id_agent_1","nom_agent"],

    colonnes_sum=[
        "prev_file_ponderee",
          "reit_24h",
       "reit_semaine",
        "appel_moins_10s",

        "appel_moins_50s",

        "recu",
        "traite",
        "traite_sl",
        "duree_appel",
        "duree_post_travail_agent",
            "r_En attente",
            "heures_pause",
         "heures_management",
       "heures_traitement",
         "heures_loguees",
       "heures_formation",
       "r_Attente",
    


        
    ],

    colonnes_display=[
        "id_agent_1",
        "nom_agent",
        
        # "recu",
        "traite",
        # "TRP",
        # "QS",
        # "%SL",
        "duree_appel",
        "DMT",
        "ACW",
        "MEA",
        "heures_pause",
       "heures_management",
       "heures_traitement",
      "heures_loguees",
      "heures_formation",
      "r_Attente",
      "Taux de dispo",
      "Taux d'occupation",
      "Taux de production"


        

    ],




    rename_cols={
        "id_agent_1":"ID",
         "nom_agent":"CSA",
        "recu": "📥 Reçu",
        "traite": "⏱ Traité",
        "TRP": "📊 TRP",
        "QS": "📈 QS",
        "%SL": "🎯 %SL",
        "DMT": "📞 DMT",
        "ACW": "⌛ ACW"
    },


)


tcd(

    ligne=["semaine","date_appel"],

    colonnes_sum=[

        "prev_file_ponderee",
          "reit_24h",
       "reit_semaine",
        "appel_moins_10s",

        "appel_moins_50s",

        "recu",
        "traite",
        "traite_sl",
        "duree_appel",
        "duree_post_travail_agent",
            "r_En attente",
            "heures_pause",
         "heures_management",
       "heures_traitement",
         "heures_loguees",
       "heures_formation",
       "r_Attente",
        
    ],

    colonnes_display=[
        "semaine",
        "date_appel",
         "prev_file_ponderee",
        "recu",
        "traite",
         "%Appel_moins_10s",
         "%Appel_moins_50s",
        "TRP",
        "QS",
        "%SL",
        "duree_appel",
        "DMT",
        "ACW",
        "MEA"
        

    ],

    rename_cols={
        "sous_campagne": "📅 sous_campagne",
         "prev_file_ponderee":"Prévision",
        "recu": "📥 Reçu",
        "traite": "⏱ Traité",
        "TRP": "📊 TRP",
        "QS": "📈 QS",
        "%SL": "🎯 %SL",
        "DMT": "📞 DMT",
        "ACW": "⌛ ACW"
    }
)



st.subheader("📊 KPI par mois (TRP / QS / SL / DMT)")

# ================================
# 📊 FONCTION KPI TRANSVERSE
# ================================
def kpi_transverse(index_col, titre):

    st.subheader(titre)

    # ================================
    # PIVOT
    # ================================
    pivot = df_filtered.pivot_table(

        index=[index_col],

        values=[
            "recu",
            "prev_file_ponderee",
            "traite",
            "traite_sl",
            "duree_appel",
            "duree_post_travail_agent"
        ],

        aggfunc="sum"

    ).reset_index()

    # ================================
    # KPI
    # ================================
    pivot["TRP"] = (
        pivot["recu"] / pivot["prev_file_ponderee"]
    ) * 100

    pivot["QS"] = (
        pivot["traite"] / pivot["recu"]
    ) * 100

    pivot["SL"] = (
        pivot["traite_sl"] / pivot["traite"]
    ) * 100

    pivot["DMT"] = (
        pivot["duree_appel"] +
        pivot["duree_post_travail_agent"]
    ) / pivot["traite"]

    # ================================
    # KPI METIER
    # ================================
    pivot["INFO_ASSISTANCE"] = (
        df_filtered
        .groupby(index_col)["regroupement_qualif"]
        .apply(
            lambda x: (
                x == "info et assistance/réclamation"
            ).sum()
        )
            .values
        / pivot["traite"]
    ) * 100

    pivot["RECLAMATION"] = (
        df_filtered
        .groupby(index_col)["regroupement_qualif"]
        .apply(
            lambda x: (
                x == "réclamation"
            ).sum()
        )
        .values
        / pivot["traite"]
    ) * 100

    # ================================
    # TABLE KPI
    # ================================
    kpi_table = pivot[
        [
            index_col,
            "TRP",
            "QS",
            "SL",
            "DMT",
            "INFO_ASSISTANCE",
            "RECLAMATION",
            "recu",
            "traite"
        ]
    ]

    # ================================
    # TRANSPOSE
    # ================================
    kpi_table = (
        kpi_table
        .set_index(index_col)
        .T
        .reset_index()
    )

    kpi_table.rename(
        columns={"index": "KPI"},
        inplace=True
    )

    # ================================
    # FORMAT
    # ================================
    months_cols = kpi_table.columns[1:]

    for col in months_cols:

        kpi_table[col] = kpi_table.apply(

            lambda row:

            # %
            f"{row[col]:.2f}%"
            if row["KPI"] in ["TRP", "QS", "SL","INFO_ASSISTANCE","RECLAMATION"]

            # TIME
            else format_hhmmss(row[col])
            if row["KPI"] == "DMT"

            # INTEGER
            else f"{row[col]:.0f}",

            axis=1
        )

    # ================================
    # DISPLAY
    # ================================
    st.dataframe(
        kpi_table,
        use_container_width=True
    )


# ================================
# 🚀 EXECUTION
# ================================

# KPI PAR MOIS
kpi_transverse(
    "mois",
    "📊 KPI PAR MOIS"
)

# KPI PAR JOUR
kpi_transverse(
    "date_appel",
    "📅 KPI PAR JOUR"
)

# KPI PAR SEMAINE
kpi_transverse(
    "semaine",
    "📆 KPI PAR SEMAINE"
)