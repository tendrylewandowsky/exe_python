import sqlite3
import os

DB_NAME = "Authentif.db"




# CRETION INDEX POUR LES data  HEURE
conn = sqlite3.connect(DB_NAME, timeout=30)

cursor = conn.cursor()
cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_data_status_agent_user
ON Data_status_agent(user)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_data_status_agent_status
ON Data_status_agent(status)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_data_status_agent_date_status
ON Data_status_agent(date_status)
""")

conn.commit()
conn.close()



# =========================
# 🔌 CONNECTION CENTRALISÉE
# WAL  = lectures simultanées pendant écriture
# NORMAL = plus rapide, suffisant pour production
# timeout=30 = attend 30s si base verrouillée
# =========================
def get_connection():
    conn = sqlite3.connect(DB_NAME, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn





# le fast api



# =========================
# 🔥 FILTRE MULTIPLE (IN)
# =========================
def add_multi_filter(sql, params, colonne, valeurs):

    # si on a des valeurs (ex: ["A", "B"])
    if valeurs:

        # on crée (?, ?, ?) selon la taille
        placeholders = ",".join("?" for _ in valeurs)

        # ajout dans la requête SQL
        sql += f" AND {colonne} IN ({placeholders}) "

        # ajout des valeurs dans les paramètres
        params.extend(valeurs)

    return sql


# =========================
# 🔥 FILTRE DATE (BETWEEN LOGIC)
# =========================
def add_date_filter(sql, params, colonne, start, end):

    # date de début
    if start:
        sql += f" AND {colonne} >= ? "
        params.append(start)

    # date de fin
    if end:
        sql += f" AND {colonne} <= ? "
        params.append(end)

    return sql


# =========================
# 🔥 FONCTION PRINCIPALE
# =========================

# =========================
# 🔥 GET FILTER OPTIONS (DISTINCT)
# =========================
def get_filters():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()



    # =========================
    # USER
    # =========================
    cursor.execute("SELECT DISTINCT user FROM Data_status_agent")
    user = [row[0] for row in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT status FROM Data_status_agent")
    status = [row[0] for row in cursor.fetchall()]


   

    conn.close()

    return {     
        "user": user,
        "status":status
    }


# =========================
# 🔥 MULTI FILTER HELPER
# =========================
def add_multi_filter(sql, params, colonne, valeurs):

    if valeurs:

        placeholders = ",".join("?" for _ in valeurs)

        sql += f" AND {colonne} IN ({placeholders}) "

        params.extend(valeurs)

    return sql


def get_tcd(
    x_axis: str,
    y_axis: str,  
    user_list=None,
    status_list=None,
    start_date=None,
    end_date=None
):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    sql = f"""
        SELECT
            {x_axis} AS x,
            {y_axis} AS y,       
            SUM(duree_sec) AS Durée
        FROM Data_status_agent
        WHERE 1=1  
    """

    params = []

  
    sql = add_multi_filter(sql, params, "user", user_list)
    sql = add_multi_filter(sql, params, "status", status_list)
    sql = add_date_filter(sql, params, "date_status", start_date, end_date)

    sql += f"""
        GROUP BY {x_axis}, {y_axis}
        ORDER BY {x_axis}, {y_axis}
    """

    cursor.execute(sql, params)

    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    result = [dict(zip(columns, row)) for row in rows]

    conn.close()
    return result




def get_login_logout(
    user_list=None,
    
    start_date=None,
    end_date=None
):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    sql = """
        SELECT
            user,
            date_status,
            MIN(heure_debut) AS debut_logue,
            MAX(heure_fin) AS fin_logue
        FROM Data_status_agent
        WHERE 1=1
    """

    params = []

    sql = add_multi_filter(sql, params, "user", user_list)
   
    sql = add_date_filter(sql, params, "date_status", start_date, end_date)

    sql += """
        GROUP BY user, date_status
        ORDER BY date_status, user
    """

    cursor.execute(sql, params)

    columns = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()

    result = [dict(zip(columns, row)) for row in rows]

    conn.close()

    return result