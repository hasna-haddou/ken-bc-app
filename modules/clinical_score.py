import streamlit as st
import pandas as pd
import numpy as np

def lire_valeur(val, for_display=False):
    """
    Nettoie les valeurs venant d'Excel.
    Si for_display est True, retourne 'Non renseigné' au lieu de None.
    """
    if isinstance(val, pd.Series):
        if val.empty:
            return "Non renseigné" if for_display else None
        val = val.iloc[0]

    if pd.isna(val) or str(val).strip() == "":
        return "Non renseigné" if for_display else None

    return val

# --- CONFIGURATION (NOUVEAU) ---
PARAMETRES = [
    "Anomalie du Contour Mammaire SD",
    "Anomalie du Surface du sein SD",
    "Anomalie Aréo-Mammelonaire SD",
    "Ecoulement Hémorragique SD",
    "Palpation SD",
    "Palpation du creux axillaire SD",
    "Palpation sus Claviculaire SD",
    "Anomalie du Contour Mammaire SG",
    "Anomalie du Surface du sein SG",
    "Anomalie Aréo-Mammelonaire SG",
    "Ecoulement Hémorragique SG",
    "Palpation SG",
    "Palpation du creux axillaire SG",
    "Palpation sus Claviculaire SG",
    "Foyers Calcifications SD",
    "Foyers Calcifications SG",
    "ADPA SD",
    "ADPA SG",
    "Antécédents Familiaux du cancer du Sein",
    "Antécédents de Maladie Mammaire"
]

def calcul_score_risque(row):
    score = 0
    details = []
    total_params = 0
    
    exclusion_values = ["Aucune", "Non", "Normal", "Libre", "Non renseigné", None, "nan"]

    for param in PARAMETRES:
        total_params += 1
        val = row.get(param)
        val_str = str(val).strip() if pd.notna(val) else "Non renseigné"
        
        # Check against exclusion list (case insensitive for safety, though list is mixed case)
        is_normal = val_str in exclusion_values or val_str.lower() in [v.lower() for v in exclusion_values if v]
        
        if not is_normal:
            score += 1
            details.append(f"+1 ({param}: {val_str})")
            
    return score, details, total_params

def interpretation_risque(score, total_params):
    if total_params == 0:
        return "Non évalué", "warning", "⚠️"
        
    ratio = score / total_params
    
    if score <= total_params * 0.33:
        return "Risque Faible", "success", "✅"
    elif score <= total_params * 0.66:
        return "Risque Intermédiaire", "warning", "⚠️"
    else:
        return "Risque Élevé", "error", "🚨"

def calcul_score_severite(row):
    score_severite = 0
    
    # Extraction sécurisée des valeurs
    grade_sbr = str(row.get("Grade SBR", "")).strip()
    envahissement = str(row.get("Envahissement ganglionnaire", "")).strip()
    try:
        taille = float(row.get("Taille de la tumeur", 0))
    except:
        taille = 0
    try:
        acr_raw = row.get("classification ACR", 0)
        if isinstance(acr_raw, str):
            if "Niveau" in acr_raw:
                acr = int(acr_raw.replace("Niveau", "").strip())
            elif acr_raw in ["IV", "ACR4"]: acr = 4
            elif acr_raw in ["V", "ACR5"]: acr = 5
            else: acr = 0
        else:
            acr = int(acr_raw)
    except:
        acr = 0
        
    adpa_sd = str(row.get("ADPA SD", "")).strip()
    adpa_sg = str(row.get("ADPA SG", "")).strip()
    calc_sd = str(row.get("Foyers Calcifications SD", "")).strip()
    calc_sg = str(row.get("Foyers Calcifications SG", "")).strip()
    palp_ax_sd = str(row.get("Palpation du creux axillaire SD", "")).strip()
    palp_ax_sg = str(row.get("Palpation du creux axillaire SG", "")).strip()
    surf_sd = str(row.get("Anomalie du Surface du sein SD", "Aucune")).strip()
    surf_sg = str(row.get("Anomalie du Surface du sein SG", "Aucune")).strip()

    # 🔴 1. Grade SBR
    if grade_sbr in ["I", "I ", "SBRI", "Grade I"]:
        score_severite += 1
    elif grade_sbr in ["II", "SBRII", "Grade II"]:
        score_severite += 2
    elif grade_sbr in ["III", "SBRIII", "Grade III"]:
        score_severite += 3

    # 🔴 2. Envahissement ganglionnaire
    if envahissement == "Oui":
        score_severite += 2

    # 🔴 3. Taille tumorale
    if taille > 50:  # en mm (5 cm)
        score_severite += 2
    elif 20 <= taille <= 50:
        score_severite += 1

    # 🟠 4. Classification ACR
    if acr == 4:
        score_severite += 1
    elif acr == 5:
        score_severite += 2

    # 🟠 5. ADPA
    if adpa_sd == "Oui" or adpa_sg == "Oui":
        score_severite += 1

    # 🟠 6. Microcalcifications
    if calc_sd == "Oui" or calc_sg == "Oui": # Assumption: "Oui" is the trigger value, based on user logic implies simple check
        score_severite += 1
        
    # User snippet check: `if foyers_calcifications_sd == "Oui"` etc.
    # Note: Previous logic checked for "suspectes"/"présentes". User snippet specifically checks "Oui".
    # I will stick to "Oui" as per snippet, but also check for other likely positives if "Oui" isn't the standard value in Excel.
    # However, to be strict with user snippet, I will check boolean-like truthiness if needed, or specific strings.
    # Let's broaden slightly to include "Suspectes" or "Présentes" if "Oui" is not used, but user snippet says "Oui".
    # I'll stick to user snippet logic + "Suspectes"/"Présentes" mapping to be safe? 
    # Actually, let's stick to the code flow:
    
    # 🟡 7. Adénopathie clinique
    if palp_ax_sd == "Oui" or palp_ax_sg == "Oui":
        score_severite += 1

    # 🟡 8. Anomalies cutanées
    if surf_sd not in ["Aucune", "Non renseigné", "nan", ""] or surf_sg not in ["Aucune", "Non renseigné", "nan", ""]:
        score_severite += 1
        
    return score_severite

def calcul_score_global(row):
    score = 0
    details = []

    # Extraction sécurisée (valeurs normalisées en str)
    palp_sd = str(row.get("Palpation SD", "")).strip()
    ecoul_sd = str(row.get("Ecoulement Hémorragique SD", "")).strip()
    # Assuming 'Antécédents de Maladie Mammaire' exists directly or mapped.
    # Previous code had: "Antécédents de Maladie Mammaire" in PARAMETRES.
    # It seems to be a single column.
    antec_maladie = str(row.get("Antécédents de Maladie Mammaire", "")).strip()
    antec_fam = str(row.get("Antécédents Familiaux du cancer du Sein", "")).strip()
    
    # Forme: SD or SG. User snippet says `patient["Forme de l'anomalie"]`
    forme_sd = str(row.get("Forme de l'anomalie SD", "")).strip()
    forme_sg = str(row.get("Forme de l'anomalie SG", "")).strip()
    
    calc_sd = str(row.get("Foyers Calcifications SD", "")).strip()
    calc_sg = str(row.get("Foyers Calcifications SG", "")).strip()
    
    # ACR: SD or SG, often global 'classification ACR' exists (from previous code)
    acr_val = row.get("classification ACR")
    try:
        if isinstance(acr_val, str):
            if "Niveau" in acr_val:
                acr = int(acr_val.replace("Niveau", "").strip())
            elif acr_val in ["IV", "ACR4"]: acr = 4
            elif acr_val in ["V", "ACR5"]: acr = 5
            else: acr = 0
        else:
            acr = int(acr_val) if pd.notna(acr_val) else 0
    except:
        acr = 0

    grade_sbr = str(row.get("Grade SBR", "")).strip()
    envahissement = str(row.get("Envahissement ganglionnaire", "")).strip()
    type_histo = str(row.get("Type Histologique", "")).strip()

    # ------------------------------
    # 1️⃣ VARIABLES CLINIQUES
    # ------------------------------

    if palp_sd == "Nodule Fixé":
        score += 1
        details.append("+1 Nodule fixé")

    if ecoul_sd == "Oui":
        score += 1
        details.append("+1 Ecoulement hémorragique")

    if antec_maladie == "Oui":
        score += 1
        details.append("+1 Antécédent mammaire")

    if antec_fam == "Oui":
        score += 1
        details.append("+1 Antécédent familial")

    # ------------------------------
    # 2️⃣ MAMMOGRAPHIE
    # ------------------------------

    # Check both breasts for shape
    if forme_sd in ["Irrégulière", "Spiculée"] or forme_sg in ["Irrégulière", "Spiculée"]:
        score += 2
        details.append("+2 Masse suspecte")

    if calc_sd == "Oui" or calc_sg == "Oui":
        score += 1
        details.append("+1 Calcifications")

    if acr in [4, 5]:
        score += 2
        details.append("+2 ACR suspect")

    # ------------------------------
    # 3️⃣ HISTOLOGIE
    # ------------------------------

    if grade_sbr in ["I", "I ", "SBRI", "Grade I"]:
        score += 1
        details.append("+1 Grade I")
    elif grade_sbr in ["II", "SBRII", "Grade II"]:
        score += 2
        details.append("+2 Grade II")
    elif grade_sbr in ["III", "SBRIII", "Grade III"]:
        score += 3
        details.append("+3 Grade III")

    if envahissement == "Oui":
        score += 2
        details.append("+2 Ganglions positifs")

    if "Carcinome" in type_histo or "carcinome" in type_histo.lower():
        score += 1
        details.append("+1 Carcinome infiltrant")
        
    return score, details

def app():
    st.title("Système de Dossier Électronique KEN-BC")

    # Upload du fichier
    uploaded_file = st.file_uploader(
        "Importer la base de données (Excel)",
        type=["xlsx"]
    )

    if uploaded_file is not None:
        try:
            df = pd.read_excel(uploaded_file, engine="openpyxl")
        except Exception as e:
            st.error(f"Erreur lors de la lecture du fichier : {e}")
            st.stop()

        # Nettoyage
        df = df.loc[:, ~df.columns.str.contains("^Unnamed")]
        df.columns = df.columns.str.strip()

        # ID automatique
        if "ID" not in df.columns:
            df.insert(0, "ID", df.index + 1)
            st.info("Colonne ID créée automatiquement.")
        
        st.success("Base de données chargée avec succès !")

        # --- OPTION: TRAITEMENT PAR LOTS (NOUVEAU) ---
        with st.expander("📊 Traitement par lots (Tous les patients)"):
            if st.button("Calculer les scores pour toute la base"):
                results = []
                for _, r in df.iterrows():
                    s, _, t = calcul_score_risque(r)
                    risk, _, _ = interpretation_risque(s, t)
                    results.append({"ID": r.get("ID"), "Score": s, "Diagnostic": risk})
                
                res_df = pd.DataFrame(results)
                st.dataframe(res_df, use_container_width=True)
                
                # Option de téléchargement
                csv = res_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    "Télécharger les résultats (CSV)",
                    csv,
                    "resultats_ken_bc.csv",
                    "text/csv",
                    key='download-csv'
                )

        # Saisie ID
        patient_id = st.number_input(
            "Entrez l'identifiant de la patiente :",
            min_value=1,
            max_value=len(df),
            step=1
        )

        patient = df[df["ID"] == patient_id]

        if not patient.empty:
            row = patient.iloc[0]

            categories = {
                "Clinique": ["Age", "Situation", "Profession", "Grossesse", "Contraception", "Traitement", "Antécédents", "Tabac", "Alcool"],
                "Radiologie": ["ACR", "Densité", "Calcification", "Contours", "Aspect", "Atténuation", "ADPA", "Foyers"],
                "Mammographie": ["Taille", "Localisation", "Forme", "Focalité", "Sein", "SD", "SG"]
            }

            def determiner_categorie(colonne):
                for categorie, mots_cles in categories.items():
                    for mot in mots_cles:
                        if mot.lower() in colonne.lower():
                            return categorie
                return "Autres"

            # --- AFFICHAGE DES CATEGORIES ---
            with st.expander("📂 Voir le dossier complet détaillé", expanded=True):
                c1, c2 = st.columns(2)
                
                donnees_par_cat = {"Clinique": {}, "Radiologie": {}, "Mammographie": {}, "Autres": {}}
                for col in df.columns:
                    if col == "ID": continue
                    cat = determiner_categorie(col)
                    donnees_par_cat[cat][col] = lire_valeur(row[col], for_display=True)

                with c1:
                    st.subheader("🩺 Données cliniques")
                    for col, val in donnees_par_cat["Clinique"].items():
                        st.write(f"**{col}** : {val}")
                    st.subheader("📸 Données radiologiques")
                    for col, val in donnees_par_cat["Radiologie"].items():
                        st.write(f"**{col}** : {val}")

                with c2:
                    st.subheader("🩻 Données mammographiques")
                    for col, val in donnees_par_cat["Mammographie"].items():
                        st.write(f"**{col}** : {val}")
                    st.subheader("📂 Autres informations")
                    for col, val in donnees_par_cat["Autres"].items():
                        st.write(f"**{col}** : {val}")

            # --- ALGORITHME KEN-BC ---
            st.markdown("---")
            st.header("🧮 Analyse & Score KEN-BC")

            score, details, score_max = calcul_score_risque(row)
            conclusion, type_msg, icon = interpretation_risque(score, score_max)

            # --- SAUVEGARDE POUR VISUALISATION & EXPORT ---
            st.session_state['patient_result'] = {
                'score': score,
                'score_max': score_max,
                'risk': conclusion,
                'details': details,
                'date': pd.Timestamp.now().strftime("%d/%m/%Y %H:%M"),
                'inputs': {
                    'Age': lire_valeur(row.get("Age"), for_display=True),
                    'ACR': lire_valeur(row.get("classification ACR"), for_display=True),
                    'Taille': lire_valeur(row.get("Taille de la tumeur"), for_display=True),
                    'Contours': lire_valeur(row.get("Contours"), for_display=True),
                    'Calcifications': lire_valeur(row.get("Foyers Calcifications SD"), for_display=True),
                    'Densité': lire_valeur(row.get("Densité SD"), for_display=True)
                }
            }

            col_score, col_result = st.columns([1, 2])
            
            with col_score:
                st.metric("Score Total", f"{score} / {score_max}")
                with st.expander("Détails du calcul"):
                    if details:
                        for d in details:
                            st.write(d)
                    else:
                        st.write("Aucun point attribué.")

            with col_result:
                if type_msg == "success":
                    st.success(f"{icon} **{conclusion}**")
                elif type_msg == "warning":
                    st.warning(f"{icon} **{conclusion}**")
                else:
                    st.error(f"{icon} **{conclusion}**")
                
                st.write("### Recommandation")
                if "Faible" in conclusion:
                    st.write("Suivi habituel recommandé selon les protocoles standards.")
                elif "Intermédiaire" in conclusion:
                    st.write("Une surveillance rapprochée ou des examens complémentaires peuvent être envisagés.")
                else:
                    st.write("Avis spécialisé urgent et biopsie fortement recommandés.")

            # --- SCORE DE SÉVÉRITÉ CLINICO-RADIOLOGIQUE ---
            st.markdown("---")
            st.subheader("Score de Sévérité Clinico-Radiologique")

            score_severite = calcul_score_severite(row)

            # 🔥 Affichage du score
            st.write(f"Score de Sévérité : {score_severite}")

            # 🎯 Classification
            if score_severite <= 5:
                st.success("Sévérité Faible")
            elif 6 <= score_severite <= 10:
                st.warning("Sévérité Modérée")
            else:
                st.error("Sévérité Élevée")

            # --- SCORE GLOBAL INTEGRÉ KEN-BC ---
            st.markdown("---")
            st.subheader("🧬 Score Global Intégré KEN-BC")
            
            score_global, details_global = calcul_score_global(row)
            
            # Update session state with global score
            st.session_state['patient_result']['score_global'] = score_global
            st.session_state['patient_result']['details_global'] = details_global
            
            st.markdown(f"## Score Total : {score_global} / 20")

            if score_global <= 6:
                st.success("🟢 Risque Faible")
            elif score_global <= 12:
                st.warning("🟠 Risque Intermédiaire")
            else:
                st.error("🔴 Risque Élevé")

            with st.expander("Détails du calcul (Global)"):
                if details_global:
                    for d in details_global:
                        st.write(d)
                else:
                    st.write("Aucun critère risque identifié.")

        else:
            st.error("Patiente introuvable avec cet ID.")
