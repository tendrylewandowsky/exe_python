import streamlit as st
import pandas as pd

# -------------------------
# 📊 DONNÉES
# -------------------------
data = {
    "Agent": ["A","B","C","A","B","C"],
    "Ventes": [1,2,3,5,6,7],
    "Cout": [1000,2000,1500,8000,1200,2500],
    "Date": [
        "2025-01-01","2025-01-01","2025-01-01",
        "2026-02-02","2026-02-02","2026-02-02"
    ]
}

df = pd.DataFrame(data)
df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%d/%m/%Y")

# -------------------------
# 🔥 IMPORTANT : pivot stable
# -------------------------
pivot = df.pivot_table(
    index="Agent",
    columns=["Date"],   # niveau 1 = date
    values=["Ventes", "Cout"],  # niveau 2 = type
    aggfunc="sum"
)

# -------------------------
# 🔥 FORCER BON ORDRE (CRUCIAL)
# -------------------------
pivot = pivot.swaplevel(0, 1, axis=1)
pivot = pivot.sort_index(axis=1, level=0)

# -------------------------
# 📊 STREAMLIT
# -------------------------
st.title("📊 Dashboard Agent x Date")

st.dataframe(pivot)