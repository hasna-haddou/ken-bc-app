import sqlite3
import pandas as pd
import os

DB_PATH = "cancer_sein.db"

def initialiser_bdd():
    """Initialise la structure de la base de données selon la structure spécifiée."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Table CLINIQUE
    cursor.execute("DROP TABLE IF EXISTS CLINIQUE;")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS CLINIQUE (
        ID_clinique INTEGER PRIMARY KEY AUTOINCREMENT,
        ID_patient TEXT,
        Cote TEXT,
        Masse_palpable TEXT,
        Localisation TEXT,
        Taille_tumeur TEXT
    )
    """)
    
    # Table RADIOLOGIE
    cursor.execute("DROP TABLE IF EXISTS RADIOLOGIE;")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS RADIOLOGIE (
        ID_radio INTEGER PRIMARY KEY AUTOINCREMENT,
        ID_patient TEXT,
        Cote TEXT,
        ACR TEXT,
        Taille_anomalie TEXT,
        Calcifications TEXT
    )
    """)
    
    # Table BIOPSIE
    cursor.execute("DROP TABLE IF EXISTS BIOPSIE;")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS BIOPSIE (
        ID_biopsie INTEGER PRIMARY KEY AUTOINCREMENT,
        ID_patient TEXT,
        Type_Histologique TEXT,
        Grade_SBR TEXT,
        Recepteur_Hormonaux TEXT,
        Envahissement_ganglionnaire TEXT
    )
    """)
    
    conn.commit()
    conn.close()

def importer_fichier_medecin(chemin_fichier):
    """
    Importation et transformation des données Excel vers la base de données SQLite.
    v4 : Utilise les noms de colonnes exacts fournis par le médecin.
    """
    try:
        # S'assurer que la BDD est initialisée avec le nouveau schéma
        initialiser_bdd()
        
        # Connexion base
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Lecture fichier Excel brut
        if hasattr(chemin_fichier, 'read'): # Si c'est un objet UploadedFile de Streamlit
            df = pd.read_excel(chemin_fichier)
        else: # Si c'est un chemin
            df = pd.read_excel(chemin_fichier)

        for index, row in df.iterrows():
            # ID patient : priorité à la colonne 'ID_patient', sinon index (1, 2, 3...)
            id_patient = str(row.get("ID_patient", index + 1))

            # ========================
            # CLINIQUE
            # ========================

            # DROIT
            cursor.execute("""
            INSERT INTO CLINIQUE (ID_patient, Cote, Masse_palpable, Localisation, Taille_tumeur)
            VALUES (?, ?, ?, ?, ?)
            """, (
                id_patient,
                "Droit",
                row.get("Palpation SD"),
                row.get("Localisation SD"),
                row.get("Taille de la tumeur ")
            ))

            # GAUCHE
            cursor.execute("""
            INSERT INTO CLINIQUE (ID_patient, Cote, Masse_palpable, Localisation, Taille_tumeur)
            VALUES (?, ?, ?, ?, ?)
            """, (
                id_patient,
                "Gauche",
                row.get("Palation du Sein SG "),
                row.get("Localisation SG"),
                row.get("Taille de la tumeur ")
            ))

            # ========================
            # RADIOLOGIE
            # ========================

            # DROIT
            cursor.execute("""
            INSERT INTO RADIOLOGIE (ID_patient, Cote, ACR, Taille_anomalie, Calcifications)
            VALUES (?, ?, ?, ?, ?)
            """, (
                id_patient,
                "Droit",
                row.get("classification ACR"),
                row.get("Taille de l'anomalie SD"),
                row.get("Foyers Calcifications SD")
            ))

            # GAUCHE
            cursor.execute("""
            INSERT INTO RADIOLOGIE (ID_patient, Cote, ACR, Taille_anomalie, Calcifications)
            VALUES (?, ?, ?, ?, ?)
            """, (
                id_patient,
                "Gauche",
                row.get("classification ACR"),
                row.get("Taille de l'anomalie SG"),
                row.get("Foyers Calcifications SG")
            ))

            # ========================
            # BIOPSIE
            # ========================

            cursor.execute("""
            INSERT INTO BIOPSIE (ID_patient, Type_Histologique, Grade_SBR,
                                 Recepteur_Hormonaux, Envahissement_ganglionnaire)
            VALUES (?, ?, ?, ?, ?)
            """, (
                id_patient,
                row.get("Type Histologique "),
                row.get("Grade SBR"),
                row.get("Recepteur Hormonaux"),
                row.get("Envahissement ganglionnaire Pn")
            ))

        conn.commit()
        conn.close()

        return "✅ Importation v4 terminée avec succès"
    except Exception as e:
        return f"❌ Erreur lors de l'importation v4 : {str(e)}"
