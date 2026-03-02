import streamlit as st
import pandas as pd
import sqlite3
import numpy as np
import re
import matplotlib.pyplot as plt
import unicodedata
from modules.database import initialiser_bdd, importer_fichier_medecin
from modules.pdf_gen import generate_pdf

# ============================================================
# 📊 FONCTION GLOBALE DE SCORE SCRP
# Utilisée par la page Médecin ET la page Score / Analyse
# ============================================================
def calculer_score_scrp(patient):
    """Calcule le score SCRP pour un patient (Series pandas ou dict).
    Colonnes attendues: 'Grade SBR', 'classification ACR' ou 'ACR', 'Taille de la tumeur ' ou 'Taille tumorale', 'Age'
    Retourne (score_total, categorie, details)
    """
    # --- Score SBR ---
    grade = str(patient.get("Grade SBR", "")).strip().upper()
    if "III" in grade:   score_sbr = 3
    elif "II" in grade:  score_sbr = 1
    else:                score_sbr = 0

    # --- Score ACR ---
    acr_raw = patient.get("classification ACR", patient.get("ACR", ""))
    acr = str(acr_raw)
    if "5" in acr:   score_acr = 2
    elif "4" in acr: score_acr = 1
    else:            score_acr = 0

    # --- Score Taille ---
    taille_raw = patient.get("Taille de la tumeur ", patient.get("Taille tumorale", None))
    try:
        # Conversion MM en CM (si le fichier contient du MM)
        t_mm = float(str(taille_raw).replace("mm", "").strip())
        t_cm = t_mm / 10
        if t_cm > 5:   score_taille = 2
        elif t_cm > 2: score_taille = 1
        else:          score_taille = 0
    except:
        score_taille = 0

    # --- Score Age ---
    try:
        age = float(patient.get("Age", 99))
        score_age = 1 if age < 50 else 0
    except:
        score_age = 0

    score_total = score_sbr + score_acr + score_taille + score_age

    if score_total <= 2:   categorie = "Faible risque"
    elif score_total <= 5: categorie = "Risque intermédiaire"
    else:                  categorie = "Haut risque"

    details = {
        "Score SBR": score_sbr, "Score ACR": score_acr,
        "Score Taille": score_taille, "Score Age": score_age
    }
    return score_total, categorie, details


# Configuration de la page
st.set_page_config(
    page_title="Modèle de Stratification Clinico-Radiopathologique du Cancer du Sein (SCRP)",
    page_icon="🎗",
    layout="wide"
)

# --- TITRE GLOBAL DE L'APPLICATION ---
st.markdown("""
<div style="
    display: flex;
    align-items: center;
    padding: 15px 0px;
">
    <div style="font-size: 35px; margin-right: 12px; color:#E91E63;">🎗</div>
    <div style="font-size: 26px; font-weight: 700; color:#C2185B;">
        Modèle de Stratification Clinico-Radiopathologique du Cancer du Sein (SCRP)
    </div>
</div>
""", unsafe_allow_html=True)

# --- STYLE GLOBAL SCIENTIFIQUE SCRP ---
st.markdown("""
<style>
    /* 🎓 PALETTE SCIENTIFIQUE SCRP */
    :root {
        --rose-accent: #B03060;
        --gris-titre: #2C2C2C;
        --gris-texte: #555555;
        --fond-principal: #F4F6F9;
        --carte-blanc: #FFFFFF;
        --bordure-carte: #E0E0E0;
    }

    /* Application globale */
    [data-testid="stAppViewContainer"] {
        background-color: var(--fond-principal);
    }

    .main {
        font-family: "Segoe UI", Arial, sans-serif;
        color: var(--gris-texte);
    }

    h1, h2, h3 {
        color: var(--gris-titre) !important;
    }

    /* Accent SCRP */
    .accent {
        color: var(--rose-accent) !important;
    }

    /* Ribbon / Title Header */
    .header-box {
        border-left: 6px solid var(--rose-accent);
        padding-left: 20px;
        margin-bottom: 30px;
        background-color: var(--carte-blanc);
        padding: 20px;
        border-radius: 4px 10px 10px 4px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }

    /* Cartes / blocs (Style bulldoze) */
    .card, .result-card, .stMetric, [data-testid="stMetricValue"] {
        background-color: var(--carte-blanc) !important;
        border: 1px solid var(--bordure-carte) !important;
        border-radius: 10px !important;
        padding: 20px !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05) !important;
        transition: 0.3s ease;
    }

    .card:hover, .result-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important;
    }

    /* Score principal */
    .score-value {
        font-size: 50px;
        font-weight: 700;
        color: var(--rose-accent);
    }

    /* Boutons personnalisés */
    div.stButton > button {
        background-color: var(--rose-accent);
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 8px;
        font-weight: 600;
        transition: 0.2s;
    }

    div.stButton > button:hover {
        background-color: #90204a; /* Rose plus foncé */
        color: white;
        transform: scale(1.02);
    }

    /* Sidebar customization */
    [data-testid="stSidebar"] {
        background-color: white;
        border-right: 1px solid var(--bordure-carte);
    }

</style>
""", unsafe_allow_html=True)

def safe_int(valeur):
    try:
        if pd.isna(valeur):
            return 0
        return int(valeur)
    except:
        return 0

def safe_text(valeur):
    """
    Fonction qui sécurise la récupération des valeurs depuis Excel/SPSS
    """
    # ✅ Si la valeur est une série pandas → prendre la première valeur
    if isinstance(valeur, pd.Series):
        if valeur.empty:
            return "Non"
        valeur = valeur.iloc[0]

    # ✅ Si valeur manquante
    if pd.isna(valeur):
        return "Non"

    # ✅ Convertir en texte propre
    valeur = str(valeur).strip()

    if valeur == "":
        return "Non"

    return valeur

# ==============================
# HELPER FUNCTIONS (BULLDOZER)
# ==============================
def clean_txt(txt):
    if not isinstance(txt, str): return str(txt)
    txt = ''.join(c for c in unicodedata.normalize('NFD', txt) if unicodedata.category(c) != 'Mn')
    return txt.lower().strip()

def get_data(label, row_data, synonymes=[], type_res="text"):
    col_trouvee = None
    label_clean = clean_txt(label)
    for col in row_data.index:
        col_clean = clean_txt(col)
        if label_clean in col_clean or any(clean_txt(syn) in col_clean for syn in synonymes):
            col_trouvee = col
            break
    valeur = row_data[col_trouvee] if col_trouvee else ""
    if type_res in ["num", "int"]:
        if pd.isna(valeur) or valeur == "": return 0.0 if type_res == "num" else 0
        txt = str(valeur).replace(',', '.')
        match = re.search(r"(\d+(\.\d+)?)", txt)
        if match:
            res = float(match.group(1))
            return res if type_res == "num" else int(res)
        return 0.0 if type_res == "num" else 0
    return str(valeur) if pd.notna(valeur) else ""

def clean_value(val):
    if pd.isna(val) or val is None or val == "": return "Non renseigné"
    return str(val)

def get_data_safe(row, df, possible_cols):
    for col in possible_cols:
        if col in df.columns:
            try: return row[col]
            except KeyError: return None
    return None

# ==============================
# FONCTIONS D'AFFICHAGE MÉDICAL
# ==============================

def afficher_mm(val):
    if pd.isna(val) or val == 0:
        return "Non renseigné"
    # S'assurer que c'est un nombre avant de formater
    try:
        val_num = float(val)
        return f"{val_num} mm"
    except:
        return str(val)

def afficher_txt(val):
    if pd.isna(val) or str(val).strip() == "":
        return "Non renseigné"
    return str(val)

def afficher_clinique(row):
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Masse palpable :**", afficher_txt(row.get("masse palpable")))
        st.write("**Ganglion clinique :**", afficher_txt(row.get("ganglion clinique")))
    with col2:
        st.write("**Taille clinique :**", afficher_mm(row.get("taille clinique")))

def afficher_imagerie(row):
    col3, col4 = st.columns(2)
    with col3:
        st.write("**Forme masse :**", afficher_txt(row.get("forme masse")))
        st.write("**Taille radio :**", afficher_mm(row.get("taille radio")))
        st.write("**Focalité :**", afficher_txt(row.get("focalite")))
    with col4:
        st.write("**Contours :**", afficher_txt(row.get("contours")))
        st.write("**Calcifications :**", afficher_txt(row.get("calcifications")))
        st.write("**ACR :**", afficher_txt(row.get("acr")))

def afficher_biopsie(row):
    st.markdown("## 🔬 BIOPSIE")
    col5, col6 = st.columns(2)
    with col5:
        st.write("**Type histologique :**", afficher_txt(row.get("type histologique")))
        st.write("**Grade SBR :**", afficher_txt(row.get("grade sbr")))
    with col6:
        st.write("**Ganglionnaire :**", afficher_txt(row.get("ganglionnaire")))
        st.write("**Récepteurs :**", afficher_txt(row.get("recepteurs")))


# Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "",
    ["Accueil", "Informations patient", "Clinique d'interface", "Score SCRP & Stratification du risque"]
)

# Mode de saisie (Fixé à Importation Excel)
if "data_mode" not in st.session_state:
    st.session_state["data_mode"] = "Importation Excel"

data_mode = st.session_state["data_mode"]

# ======================================================
# PAGES
# ======================================================

if page == "Accueil":
    st.markdown("""
    <div style="background-color:white; padding:30px; border-radius:18px; box-shadow:0 6px 20px rgba(0,0,0,0.08); border-left:6px solid #C2185B; margin-bottom: 25px;">
    <h1 style="color:#C2185B; font-size:36px; margin-bottom:10px;">Bienvenue sur la plateforme SCRP 🎗</h1>
    <p style="color:#555; font-size:16px;">Le Modèle de Stratification Clinico-Radiopathologique (SCRP) est un outil d’aide à la décision conçu pour optimiser la prise en charge des patientes atteintes d’un cancer du sein.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<h3 style='color: #2D2D2D; margin-bottom: 20px;'>🔍 Explorez les Modules</h3>", unsafe_allow_html=True)

    m_col1, m_col2, m_col3, m_col4 = st.columns(4)

    with m_col1:
        st.markdown('''
        <div class="result-card" style="height: 250px;">
            <div style="font-size: 40px; margin-bottom: 15px;">📋</div>
            <div class="subtitle" style="margin-bottom: 10px;">Données</div>
            <p style="font-size: 13px; color: #6B7280;">Saisie sécurisée et import des informations médicales patientes.</p>
        </div>
        ''', unsafe_allow_html=True)

    with m_col2:
        st.markdown('''
        <div class="result-card" style="height: 250px;">
            <div style="font-size: 40px; margin-bottom: 15px;">🩺</div>
            <div class="subtitle" style="margin-bottom: 10px;">Médecin</div>
            <p style="font-size: 13px; color: #6B7280;">Dashboard de visualisation des variables cliniques et radiologiques.</p>
        </div>
        ''', unsafe_allow_html=True)

    with m_col3:
        st.markdown('''
        <div class="result-card" style="height: 250px;">
            <div style="font-size: 40px; margin-bottom: 15px;">🎯</div>
            <div class="subtitle" style="margin-bottom: 10px;">Analyse</div>
            <p style="font-size: 13px; color: #6B7280;">Calcul du score SCRP et stratification du niveau de gravité.</p>
        </div>
        ''', unsafe_allow_html=True)

    with m_col4:
        st.markdown('''
        <div class="result-card" style="height: 250px;">
            <div style="font-size: 40px; margin-bottom: 15px;">📄</div>
            <div class="subtitle" style="margin-bottom: 10px;">Rapport</div>
            <p style="font-size: 13px; color: #6B7280;">Génération et exportation de comptes rendus diagnostiques.</p>
        </div>
        ''', unsafe_allow_html=True)

    st.divider()

    a_col1, a_col2 = st.columns([2, 1])

    with a_col1:
        st.markdown("""
        <h3 style='color: #C2185B;'>💡 À propos du projet SCRP</h3>
        <p style='text-align: justify; line-height: 1.6;'>
        Ce projet se concentre sur une population souvent exclue des programmes de dépistage systématique : les femmes <b>de moins de 40 ans</b> et celles <b>de 70 ans et plus</b>.
        L'intégration des données Cliniques, Radiologiques (ACR) et Pathologiques (SBR) permet de fournir une stratification précise pour guider les choix thérapeutiques.
        </p>
        """, unsafe_allow_html=True)
        st.info("Utilisez le menu latéral pour commencer la saisie ou l'analyse des données.")

    with a_col2:
        st.markdown('''
        <div style="background-color: white; padding: 20px; border-radius: 12px; border: 1px solid #E5E7EB; text-align: center;">
            <div style="color: #6B7280; font-weight: 600; margin-bottom: 10px;">POPULATION CIBLE</div>
            <div style="font-size: 24px; font-weight: 700; color: #C2185B;">&lt; 40 ans & &ge; 70 ans</div>
        </div>
        ''', unsafe_allow_html=True)

    st.markdown("""
    <hr style="margin:40px 0 20px 0; border:1px solid #eee;">
    <div style="background-color:white; padding:25px; border-radius:14px; box-shadow:0 4px 15px rgba(0,0,0,0.06);">
        <h4 style="color:#C2185B; margin-bottom:15px;">🎓 Projet Académique</h4>
        <p style="color:#444; font-size:15px; line-height:1.7;">
            <b>Conceptrice :</b> Hasna Haddou<br>
            <b>Email :</b> hasnahaddou770@gmail.com<br>
            <b>Application :</b> Plateforme SCRP – Modèle de Stratification Clinico-Radiopathologique du Cancer du Sein<br>
            <b>Année universitaire :</b> 2024 – 2025
        </p>
    </div>
    """, unsafe_allow_html=True)

elif page == "Informations patient":
    st.title("📋 Données patient")
    st.sidebar.subheader("Source des données")

    df_info = None
    selected_patient = None

    uploaded_file_info = st.sidebar.file_uploader(
        "Importer un fichier Excel",
        type=["xlsx", "csv"],
        key="info_uploader"
    )

    if uploaded_file_info is not None:
        try:
            if uploaded_file_info.name.endswith('.csv'):
                df_info = pd.read_csv(uploaded_file_info)
            else:
                df_info = pd.read_excel(uploaded_file_info)

            df_info.columns = df_info.columns.str.strip().str.lower()
            df_info.columns = df_info.columns.str.replace("é", "e").str.replace("è", "e").str.replace("ê", "e")
            df_info.columns = df_info.columns.str.replace("à", "a").str.replace("ù", "u").str.replace("ô", "o").str.replace("ç", "c")

            mapping = {}
            for col in df_info.columns:
                c = col
                if "mode" in c and "couverture" in c:
                    mapping[col] = "mode de couverture"
                elif "cycle" in c and "menstruel" in c:
                    mapping[col] = "cycle menstruel"
                elif "tabac" in c:
                    mapping[col] = "consommation tabac"
                elif "alcool" in c:
                    mapping[col] = "consommation alcool"
                elif "mammaire" in c:
                    mapping[col] = "antecedent des maladies mammaire"
                elif "famil" in c and "sein" in c:
                    mapping[col] = "antecedent familiaux des cancer du sein"

            df_info = df_info.rename(columns=mapping)

            if "identite" not in df_info.columns:
                df_info["identite"] = ["PAT_" + str(i).zfill(3) for i in range(len(df_info))]
                st.sidebar.info("Colonne 'identite' créée automatiquement")

            st.sidebar.success("Fichier chargé avec succès ✅")

        except Exception as e:
            st.sidebar.error(f"Erreur lors du chargement : {e}")

    if df_info is not None:
        selected_patient = st.sidebar.selectbox(
            "Sélectionner un patient",
            df_info["identite"],
            key="info_patient_select"
        )

    if data_mode == "Saisie manuelle":
        st.subheader("Informations Patient - Saisie Manuelle")
        import os
        path_modalites = os.path.join("Data", "Autres âges.xlsx")
        
        df_modalites = None
        if os.path.exists(path_modalites):
            try:
                df_modalites = pd.read_excel(path_modalites)
                df_modalites.columns = df_modalites.columns.str.strip().str.lower()
            except: pass

        def get_modalites(colonne, defaults):
            if df_modalites is not None and colonne in df_modalites.columns:
                valeurs = df_modalites[colonne].dropna().astype(str).str.strip().unique().tolist()
                return sorted(valeurs) if valeurs else defaults
            return defaults

        st.title("Données démographiques")
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Âge", min_value=10, max_value=100, value=30)
            categorie_age = st.selectbox("Catégorie d'âge", ["<40", "40-50", ">50"])
            situation_familiale = st.selectbox("Situation familiale", ["Célibataire", "Mariée", "Divorcée", "Veuve"])
            adresse = st.text_input("Adresse de résidence")
        with col2:
            provenance = st.selectbox("Provenance", get_modalites("provenance", ["SK", "K", "SS", "Autre"]))
            profession = st.selectbox("Profession", get_modalites("profession", ["Femme au foyer", "Employée", "Autre", "Fonctionnaire", "Etudiante"]))
            mode_couverture = st.selectbox("Mode de Couverture Sociale", options=["RAMED", "CNSS", "AMO", "AUTRE", "NON COVERTURE"], key="mode_couverture_man")

        st.title("Données gynécologiques")
        col3, col4 = st.columns(2)
        with col3:
            cycle_menstruel = st.selectbox("Cycle menstruel", ["Régulier", "Irrégulier", "Ménopause"])
            date_regles = st.text_input("Date dernières règles")
            age_premiere_grossesse = st.number_input("Âge première grossesse", min_value=10, max_value=60, value=25)
            nombre_grossesses = st.number_input("Nombre de grossesses (G)", min_value=0, value=0)
            nombre_accouchements = st.number_input("Nombre d'accouchements (P)", min_value=0, value=0)
        with col4:
            contraception = st.selectbox("Contraception hormonale", ["Oui", "Non"], index=1)
            duree_pilule = st.number_input("Durée de la pilule (mois)", min_value=0, value=0)
            traitement_substitutif = st.selectbox("Traitement hormonal substitutif", ["Oui", "Non"], index=1)
            duree_traitement = st.number_input("Durée traitement substitutif (mois)", min_value=0, value=0)

        st.title("Facteurs de risque")
        col5, col6 = st.columns(2)
        with col5:
            atcd_mammaire = st.selectbox("Antécédents des maladies mammaires", get_modalites("antecedent des maladies mammaire", ["Non", "Nodule", "Mastose"]))
            atcd_familial_affichage = st.selectbox("Antécédents familiaux du cancer du sein", options=["Non", "La mére", "Sœur", "Autres"])
            atcd_familial = "Simple" if atcd_familial_affichage == "La mére" else atcd_familial_affichage
        with col6:
            tabac = st.selectbox("Consommation de tabac", ["Oui", "Non"], index=1)
            alcool = st.selectbox("Consommation d'alcool", ["Oui", "Non"], index=1)

        patient = {
            "age": age, "categorie d'age": categorie_age, "situation familiale": situation_familiale,
            "adresse de residence": adresse, "provenance": provenance, "profession": profession,
            "mode de couverture": mode_couverture, "cycle menstruel": cycle_menstruel, "ddr": date_regles,
            "age de la premiere grossesse": age_premiere_grossesse, "g nbr": nombre_grossesses, "p nbr": nombre_accouchements,
            "contraception hormonale": contraception, "duree d'utilisation de la pilule": duree_pilule,
            "traitement hormonal substitutif": traitement_substitutif, "duree d'utilisation substitutif": duree_traitement,
            "consommation tabac": tabac, "consommation alcool": alcool,
            "antecedent des maladies mammaire": atcd_mammaire, "antecedent familiaux des cancer du sein": atcd_familial,
            "identite": "Patient Manuel"
        }
        st.session_state["patient"] = patient
        st.success("Informations saisies avec succès.")

    elif selected_patient and df_info is not None:
        patient = df_info[df_info["identite"] == selected_patient].iloc[0]
        st.session_state["patient"] = patient
        st.session_state["df"] = df_info

        st.header("Données démographiques")
        col1, col2 = st.columns(2)
        with col1:
            st.number_input("Age", value=safe_int(patient.get("age")), key=f"age_{selected_patient}")
            st.selectbox("Catégorie d'âge", ["<40", "40-50", ">50"], key=f"cat_{selected_patient}")
            st.text_input("Situation familiale", value=safe_text(patient.get("situation familiale")))
            st.text_input("Adresse de résidence", value=safe_text(patient.get("adresse de residence")))
        with col2:
            st.text_input("Provenance", value=safe_text(patient.get("provenance")))
            st.text_input("Profession", value=safe_text(patient.get("profession")))
            st.text_input("Mode couverture sociale", value=safe_text(patient.get("mode de couverture")))

        st.header("Données gynécologiques")
        col3, col4 = st.columns(2)
        with col3:
            st.text_input("Cycle menstruel", value=safe_text(patient.get("cycle menstruel")))
            st.text_input("Date dernière règles", value=safe_text(patient.get("ddr")))
            st.number_input("Age première grossesse", value=safe_int(patient.get("age de la premiere grossesse")))
        with col4:
            st.text_input("Contraception hormonale", value=safe_text(patient.get("contraception hormonale")))
            st.number_input("Durée pilule (mois)", min_value=0, value=safe_int(patient.get("duree d'utilisation de la pilule")))

        st.header("Facteurs de risque")
        col5, col6 = st.columns(2)
        with col5:
            st.text_input("Antécédents mammaires", value=safe_text(patient.get("antecedent des maladies mammaire")))
            st.text_input("Antécédents familiaux", value=safe_text(patient.get("antecedent familiaux des cancer du sein")))
        with col6:
            st.text_input("Consommation Tabac", value=safe_text(patient.get("consommation tabac")))
            st.text_input("Consommation Alcool", value=safe_text(patient.get("consommation alcool")))

elif page == "Clinique d'interface":
    st.header("👨‍⚕️ Interface clinique - Importation Excel")
    uploaded_file = st.file_uploader("Charger fichier Excel", type=["xlsx"], key="med_uploader_main")

    if uploaded_file is not None:
        try:
            df = pd.read_excel(uploaded_file)
            if "ID" in df.columns: df = df.drop(columns=["ID"])
            df.insert(0, "ID", range(1, len(df) + 1))
            df = df.fillna("Non renseigné")
            st.success("Fichier chargé avec succès ✅")

            if st.button("📥 Importer dans la base de données"):
                res = importer_fichier_medecin(uploaded_file)
                st.success(res)
            
            id_col = "ID_patient" if "ID_patient" in df.columns else "ID"
            selected_id = st.selectbox("Choisir ID patient", df[id_col].unique(), key="med_sel_id_main")
            row_data = df[df[id_col] == selected_id].iloc[0]
            id_search = str(selected_id)

            st.markdown("### 🧧 Synthèse Patient & Score SCRP")
            score_val, score_cat, score_details = calculer_score_scrp(row_data)

            ms = st.columns(5)
            ms[0].metric("📅 Âge", row_data.get("Age", "?"))
            ms[1].metric("🔬 SBR", row_data.get("Grade SBR", "?"))
            ms[2].metric("🧠 ACR", row_data.get("classification ACR", row_data.get("ACR", "?")))
            ms[3].metric("📏 Taille (cm)", row_data.get("Taille de la tumeur ", row_data.get("Taille tumorale", "?")))
            ms[4].metric("📊 Score SCRP", score_val)

            st.progress(min(score_val / 8, 1.0))
            if score_cat == "Faible risque": 
                st.success(f"✅ Note : **{score_val}/8** → {score_cat}")
            elif score_cat == "Risque intermédiaire": 
                st.warning(f"⚠️ Note : **{score_val}/8** → {score_cat}")
            else: 
                st.error(f"🔴 Note : **{score_val}/8** → {score_cat}")

            st.session_state["patient_id"] = str(selected_id)
            st.session_state["score"] = score_val
            st.session_state["categorie"] = score_cat
            st.session_state["patient"] = row_data.to_dict()

            # --- AFFICHAGE DIRECT DES ASPECTS ---
            st.header("🩺 Clinique Aspect")
            col_cl1, col_cl2 = st.columns(2)
            with col_cl1:
                st.subheader("Sein Droit")
                st.write(f"• **Masse palpable** : {row_data.get('Palpation SD', 'Non renseigné')}")
                st.write(f"• **Localisation** : {row_data.get('Localisation SD', 'Non renseigné')}")
                st.write(f"• **Taille de la tumeur** : {row_data.get('Taille de la tumeur ', 'Non renseigné')}")
            with col_cl2:
                st.subheader("Sein Gauche")
                st.write(f"• **Masse palpable** : {row_data.get('Palation du Sein SG ', row_data.get('Palpation SG', 'Non renseigné'))}")
                st.write(f"• **Localisation** : {row_data.get('Localisation SG', 'Non renseigné')}")
                st.write(f"• **Taille de la tumeur** : {row_data.get('Taille de la tumeur ', 'Non renseigné')}")

            st.divider()
            st.header("🧠 Aspect radiologique")
            col_ra1, col_ra2 = st.columns(2)
            with col_ra1:
                st.subheader("Sein Droit")
                st.write(f"• **ACR** : {row_data.get('classification ACR', row_data.get('ACR SD', 'Non renseigné'))}")
                cle_taille_sd = "Taille de l'anomalie SD"
                taille_sd = row_data.get(cle_taille_sd, "Non renseigné")
                st.write(f"• **Anomalie de taille** : {taille_sd}")
                st.write(f"• **Calcifications** : {row_data.get('Foyers Calcifications SD', 'Non renseigné')}")
            with col_ra2:
                st.subheader("Sein Gauche")
                st.write(f"• **ACR** : {row_data.get('classification ACR', row_data.get('ACR SG', 'Non renseigné'))}")
                cle_taille_sg = "Taille de l'anomalie SG"
                taille_sg = row_data.get(cle_taille_sg, "Non renseigné")
                st.write(f"• **Anomalie de taille** : {taille_sg}")
                st.write(f"• **Calcifications** : {row_data.get('Foyers Calcifications SG', 'Non renseigné')}")

            st.divider()
            st.header("🔬 Aspect Biopsique")
            st.write(f"• **Grade SBR** : {row_data.get('Grade SBR', 'Non renseigné')}")
            st.write(f"• **Récepteurs hormonaux** : {row_data.get('Recepteur Hormonaux', 'Non renseigné')}")
            st.write(f"• **Envahissement ganglionnaire** : {row_data.get('Envahissement ganglionnaire Pn', 'Non renseigné')}")

            with st.expander("Voir l'intégralité des données du fichier Excel"):
                st.dataframe(row_data.to_frame().T, use_container_width=True)

        except Exception as e:
            st.error(f"Erreur : {e}")


elif page == "Score SCRP & Stratification du risque":
    st.title("� Analyse globale – Modèle SCRP calibré")

    uploaded_file = st.file_uploader("Importer le fichier Excel", type=["xlsx"], key="global_analyser_calibrated")

    if uploaded_file is not None:
        df_pop = pd.read_excel(uploaded_file)
        df_pop.columns = df_pop.columns.str.strip()

        # Nettoyage
        if "Grade SBR" in df_pop.columns:
            df_pop["Grade SBR"] = df_pop["Grade SBR"].astype(str).str.strip().str.upper().str.replace(" ", "")
        
        if "classification ACR" in df_pop.columns:
            df_pop["classification ACR"] = pd.to_numeric(df_pop["classification ACR"], errors="coerce")

        col_t = "Taille de la tumeur" if "Taille de la tumeur" in df_pop.columns else "Taille de la tumeur "
        if col_t in df_pop.columns:
            df_pop[col_t] = pd.to_numeric(df_pop[col_t], errors="coerce")

        # ==========================
        # PONDÉRATION OFFICIELLE
        # ==========================
        # 1️⃣ SBR
        mapping_sbr = {"SBRI": 0, "SBRII": 1, "SBRIII": 3}
        df_pop["Points_SBR"] = df_pop["Grade SBR"].map(mapping_sbr).fillna(0)

        # 2️⃣ ACR
        mapping_acr = {3: 0, 4: 1, 5: 2}
        df_pop["Points_ACR"] = df_pop["classification ACR"].map(mapping_acr).fillna(0)

        # 3️⃣ Taille tumorale (en mm → conversion en cm)
        if col_t in df_pop.columns:
            df_pop["Taille_cm"] = df_pop[col_t] / 10
            df_pop["Points_Taille"] = 0
            df_pop.loc[(df_pop["Taille_cm"] > 2) & (df_pop["Taille_cm"] <= 5), "Points_Taille"] = 1
            df_pop.loc[df_pop["Taille_cm"] > 5, "Points_Taille"] = 2
        else:
            df_pop["Points_Taille"] = 0

        # 4️⃣ Âge
        df_pop["Points_Age"] = 0
        if "Age" in df_pop.columns:
            df_pop.loc[df_pop["Age"] < 50, "Points_Age"] = 1

        # ==========================
        # SCORE TOTAL (0–8)
        # ==========================
        df_pop["Score SCRP"] = (
            df_pop["Points_SBR"] +
            df_pop["Points_ACR"] +
            df_pop["Points_Taille"] +
            df_pop["Points_Age"]
        )

        # ==========================
        # STRATIFICATION
        # ==========================
        def stratification_calibrated(score):
            if score <= 2:
                return "Faible risque"
            elif score <= 5:
                return "Risque intermédiaire"
            else:
                return "Haut risque"

        df_pop["Catégorie de risque"] = df_pop["Score SCRP"].apply(stratification_calibrated)

        # ==========================
        # STATISTIQUES
        # ==========================
        st.subheader("� Statistiques globales")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Patientes", len(df_pop))
        col2.metric("Score moyen", round(df_pop["Score SCRP"].mean(), 2))
        col3.metric("Score min", df_pop["Score SCRP"].min())
        col4.metric("Score max", df_pop["Score SCRP"].max())

        st.write("Écart-type :", round(df_pop["Score SCRP"].std(), 2))

        # ==========================
        # RÉPARTITION
        # ==========================
        st.subheader("📊 Stratification du risque")
        
        # Ordre logique médical
        ordre_risque = ["Faible risque", "Risque intermédiaire", "Haut risque"]

        # Compter les effectifs (basé sur df_pop)
        risk_counts = df_pop["Catégorie de risque"].value_counts().reindex(ordre_risque, fill_value=0)

        # Calcul pourcentage
        risk_percent = (risk_counts / risk_counts.sum() * 100).round(1)

        # Créer tableau propre
        table_risque = pd.DataFrame({
            "Catégorie de risque": ordre_risque,
            "Effectif": risk_counts.values,
            "Pourcentage (%)": risk_percent.values
        })

        # Afficher le tableau
        st.dataframe(table_risque, use_container_width=True)

        # Couleurs médicalement correctes
        couleurs = {
            "Faible risque": "green",
            "Risque intermédiaire": "orange",
            "Haut risque": "red"
        }

        # Graphe corrigé (Style Scientifique Minimaliste)
        plt.style.use("default")
        plt.rcParams.update({
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
        })

        fig, ax = plt.subplots(figsize=(6, 4))
        bars = ax.bar(
            table_risque["Catégorie de risque"],
            table_risque["Effectif"],
            color=[couleurs[r] for r in table_risque["Catégorie de risque"]],
            width=0.6,
            edgecolor="black",
            linewidth=0.6
        )

        # Ajouter les valeurs au-dessus des barres
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height + (max(table_risque["Effectif"]) * 0.02 if max(table_risque["Effectif"]) > 0 else 0.5), # Dynamic offset
                f"{int(height)}",
                ha="center",
                va="bottom"
            )

        ax.set_xlabel("")
        ax.set_ylabel("Nombre de patientes")
        ax.set_title("Stratification du risque")

        # Supprimer cadre supérieur et droit (style scientifique)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        plt.xticks(rotation=25)
        plt.tight_layout()
        st.pyplot(fig, use_container_width=False)

        # ==========================
        # VALIDATION INTERNE SBR III
        # ==========================
        st.subheader("🔬 Validation interne biologique")
        if "Grade SBR" in df_pop.columns:
            # 1️⃣ Identification robuste des SBR III
            df_pop["SBR_III"] = df_pop["Grade SBR"].astype(str).str.contains("III", case=False, na=False)

            # 2️⃣ Tableau de validation biologique
            # On groupe par la catégorie de risque déjà calculée (Catégorie de risque)
            ordre_risque = ["Faible risque", "Risque intermédiaire", "Haut risque"]
            
            table_validation = (
                df_pop.groupby("Catégorie de risque")
                .agg(
                    Effectif=("Catégorie de risque", "count"),
                    SBR_III_n=("SBR_III", "sum")
                )
                .reindex(ordre_risque, fill_value=0)
            )

            # 3️⃣ Calcul du pourcentage intra-groupe
            table_validation["% SBR III"] = (
                table_validation["SBR_III_n"] /
                table_validation["Effectif"].replace(0, np.nan) * 100
            ).round(1).fillna(0)

            # Affichage
            st.dataframe(table_validation, use_container_width=True)


st.markdown("---")
st.caption("🎗 Outil d’aide à la décision. Ne remplace pas le jugement clinique. Données anonymisées. Projet KEN-BC 2024-2025.")
