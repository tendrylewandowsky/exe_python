import sqlite3
import os

DB_NAME = "Authentif.db"

conn = sqlite3.connect(DB_NAME, timeout=30)

cursor = conn.cursor()

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_user
ON Data_sentinel_certif(user)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_status
ON Data_sentinel_certif(status)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_date_traitement
ON Data_sentinel_certif(date_traitement)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_motifs
ON Data_sentinel_certif(motifs)
""")

conn.commit()
conn.close()

print("Index créés avec succès")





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


# =========================
# 🏗️ INIT DB
# =========================
# def init_db():
#     conn = get_connection()
#     cursor = conn.cursor()

    # cursor.execute("""
    # CREATE TABLE IF NOT EXISTS acces (
    #     name TEXT,
    #     mdp TEXT
    # )
    # """)

    # cursor.execute("DELETE FROM acces")
    # cursor.execute("INSERT INTO acces VALUES (?, ?)", ("admin", "1234"))

    # conn.commit()
    # conn.close()


# =========================
# 🔐 CHECK USER
# =========================
def check_user(nom, motpasse):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM acces WHERE name=? AND mdp=?",
        (nom, motpasse)
    )

    result = cursor.fetchone()
    conn.close()

    return result is not None


# =========================
# 👤 USER EXISTS
# =========================
def user_exists(name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM acces WHERE name=?",
        (name,)
    )

    result = cursor.fetchone()
    conn.close()

    return result is not None


# =========================
# 📝 INSERTION LOGIN
# =========================
def insertion(nom, mdp):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO datalist (name, mdp) VALUES (?, ?)",
        (nom, mdp)
    )

    conn.commit()
    conn.close()


# =========================
# 📋 INSERTION TRAITEMENT
# =========================
def insertion_traitement(

    user,
    status,
    page,
    date_traitement,
    heure_debut,
    heure_fin,
    mois,
    jour,
    tranche,
    duree,

    EquipeResponsable,
    UtilisateurResponsable,
    Msidin,
    type_activite,
    date_creation,
    PieceoriginaleCopie,
    motifs,

    SL_1h,
    SL_12h,
    SL_24h,
    SL_36h,
    SL_72h,
    SL_720h

):

    try:

        # ── Connexion WAL centralisée ──
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Data_sentinel_certif(
                user,
                status,
                page,
                date_traitement,
                heure_debut,
                heure_fin,
                mois,
                jour,
                tranche,
                duree,

                EquipeResponsable,
                UtilisateurResponsable,
                Msidin,
                type_activite,
                date_creation,
                PieceoriginaleCopie,
                motifs,

                SL_1h,
                SL_12h,
                SL_24h,
                SL_36h,
                SL_72h,
                SL_720h
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?
            )
        """, (
            user,
            status,
            page,
            date_traitement,
            heure_debut,
            heure_fin,
            mois,
            jour,
            tranche,
            duree,

            EquipeResponsable,
            UtilisateurResponsable,
            Msidin,
            type_activite,
            date_creation,
            PieceoriginaleCopie,
            motifs or "none",

            SL_1h,
            SL_12h,
            SL_24h,
            SL_36h,
            SL_72h,
            SL_720h
        ))

        conn.commit()
        print("✅ INSERTION TRAITEMENT OK")

    except Exception as e:
        print("❌ ERREUR INSERTION TRAITEMENT")
        print(e)

    finally:
        # ── Toujours fermer la connexion ──
        try:
            conn.close()
        except:
            pass


# =========================
# ⏱️ INSERTION STATUS AGENT
# =========================
def insertion_status(

    user,
    status,
    date_status,
    heure_debut,
    heure_fin,
    duree,
    duree_sec

):

    try:

        # ── Connexion WAL centralisée ──
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Data_status_agent(
                user,
                status,
                date_status,
                heure_debut,
                heure_fin,
                duree,
                duree_sec
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user,
            status,
            date_status,
            heure_debut,
            heure_fin,
            duree,
            duree_sec
        ))

        conn.commit()
        print("✅ INSERTION STATUS OK")

    except Exception as e:
        print("❌ ERREUR INSERTION STATUS")
        print(e)

    finally:
        # ── Toujours fermer la connexion ──
        try:
            conn.close()
        except:
            pass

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
    # STATUS
    # =========================
    cursor.execute("SELECT DISTINCT status FROM Data_sentinel_certif")
    status = [row[0] for row in cursor.fetchall()]

    # =========================
    # EQUIPE
    # =========================
    cursor.execute("SELECT DISTINCT EquipeResponsable FROM Data_sentinel_certif")
    equipe = [row[0] for row in cursor.fetchall()]

    # =========================
    # USER
    # =========================
    cursor.execute("SELECT DISTINCT user FROM Data_sentinel_certif")
    user = [row[0] for row in cursor.fetchall()]

    # =========================
    # MOTIFS
    # =========================
    cursor.execute("SELECT DISTINCT motifs FROM Data_sentinel_certif")
    motifs = [row[0] for row in cursor.fetchall()]

    # =========================
    # ACTIVITE
    # =========================
    cursor.execute("SELECT DISTINCT activite FROM Data_sentinel_certif")
    activite = [row[0] for row in cursor.fetchall()]

    conn.close()

    return {
        "status": status,
        "equipe": equipe,
        "user": user,
        "motifs": motifs,
        "activite": activite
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
    z_axis: str,
    status_list=None,
    equipe_list=None,
    user_list=None,
    motifs_list=None,
    activite_list=None,
    start_date=None,
    end_date=None
):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    sql = f"""
        SELECT
            {x_axis} AS x,
            {y_axis} AS y,
            {z_axis} AS z,

            COUNT(*) AS traite,
            SUM(duree) AS Durée,

           

            SUM(sl_1h)   AS sl_1h,
            SUM(sl_12h)  AS sl_12h,
            SUM(sl_24h)  AS sl_24h,
            SUM(sl_36h)  AS sl_36h,
            SUM(sl_72h)  AS sl_72h,
            SUM(sl_720h) AS sl_720h

  
        FROM Data_sentinel_certif
        WHERE 1=1

      
    """

    params = []

    sql = add_multi_filter(sql, params, "status", status_list)
    sql = add_multi_filter(sql, params, "EquipeResponsable", equipe_list)
    sql = add_multi_filter(sql, params, "user", user_list)
    sql = add_multi_filter(sql, params, "motifs", motifs_list)
    sql = add_multi_filter(sql, params, "activite", activite_list)

    sql = add_date_filter(sql, params, "date_traitement", start_date, end_date)

    sql += f"""
        GROUP BY {x_axis}, {y_axis},{z_axis}
        ORDER BY {x_axis}, {y_axis},{z_axis}
    """

    cursor.execute(sql, params)

    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    result = [dict(zip(columns, row)) for row in rows]

    conn.close()
    return result