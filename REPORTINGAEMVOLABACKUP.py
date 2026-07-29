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
    return pd.read_csv(path, sep="\t", encoding="latin-1", encoding_errors="ignore")

df = load_data()

liste_colonnes = df.columns.tolist()

st.subheader("📊 Liste des colonnes du dataset")

for col in liste_colonnes:
    st.write(col)

# ================================
# 🧹 CLEAN NUMERIC
# ================================
num_cols = [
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
    "regroupement_qualif",
    "concat_typo"
]

cols_ui = st.columns(6)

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
    total["DMT"] = ((total["duree_post_travail_agent"]+total["duree_appel"]) / total["traite"])

    pivot.loc[len(pivot)] = total

    # ================= FORMAT % =================
    for col in ["TRP", "QS", "%SL"]:
        pivot[col] = pivot[col].apply(lambda x: f"{x:.2f}%")




    # ================= FORMAT TIME =================
    for col in ["duree_appel",
    "duree_post_travail_agent",
    "ACW",
    "DMT",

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
        "recu",
        "traite",
        "traite_sl",
        "duree_appel",
        "duree_post_travail_agent",
        "heures_pause",
    ],

    colonnes_display=[
        "date_appel",
        "recu",
        "traite",
        "TRP",
        "QS",
        "%SL",
        "duree_appel",
        "DMT",
        "ACW",
        "heures_pause",

    ],

    rename_cols={
        "date_appel": "📅 Date",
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

    ligne=["sous_campagne"],

    colonnes_sum=[
        "prev_file_ponderee",
        "recu",
        "traite",
        "traite_sl",
        "duree_appel",
        "duree_post_travail_agent",
        
    ],

    colonnes_display=[
        "sous_campagne",
        "recu",
        "traite",
        "TRP",
        "QS",
        "%SL",
        "duree_appel",
        "DMT",
        "ACW",
        

    ],

    rename_cols={
        "sous_campagne": "📅 sous_campagne",
        "recu": "📥 Reçu",
        "traite": "⏱ Traité",
        "TRP": "📊 TRP",
        "QS": "📈 QS",
        "%SL": "🎯 %SL",
        "DMT": "📞 DMT",
        "ACW": "⌛ ACW"
    }
)