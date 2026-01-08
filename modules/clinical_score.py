import streamlit as st
import datetime

def app():
    st.header("Évaluation du Risque - KEN-BC")
    st.write("Outil d'aide au diagnostic pour les femmes hors cible (<40 ans et ≥70 ans) [3].")

    # Utilisation d'un formulaire pour regrouper les saisies
    with st.form("diagnostic_form"):
        st.subheader("Saisie des variables clinico-radiologiques")

        # 1. Âge (Variable pour déterminer le point "Hors cible") [1]
        age = st.number_input("Âge de la patiente", min_value=1, max_value=110, value=40)

        # 2. Classification ACR (Score ≥ 4 = +3 points) [1]
        options_acr = ["ACR 1", "ACR 2", "ACR 3", "ACR 4", "ACR 5"]
        acr = st.selectbox("Classification ACR (BI-RADS)", options_acr)

        # 3. Taille de la lésion (> 2 cm = +1 point) [1]
        taille = st.number_input("Taille de la lésion (en cm)", min_value=0.0, step=0.1)

        # 4. Contours radiologiques (Irréguliers = +2 points) [1]
        contours = st.radio("Contours radiologiques", ["Réguliers", "Irréguliers"])

        # 5. Calcifications (Présentes = +1 point) [1]
        calcifications = st.radio("Calcifications", ["Absentes", "Présentes"])

        # 6. Densité mammaire (Élevée = +1 point) [1]
        # Correction de l'erreur 'Type B' en utilisant des noms complets et cohérents
        options_densite = ["Type A (Adipeux)", "Type B (Fibro-glandulaire)", "Type C (Hétérogène)", "Type D (Dense)"]
        densite = st.selectbox("Densité mammaire", options_densite)

        # BOUTON DE VALIDATION (Règle l'erreur 'Missing Submit Button')
        submit_button = st.form_submit_button("Calculer le score de risque")

    # Logique de calcul après avoir cliqué sur le bouton
    if submit_button:
        score_total = 0
        details = [] # Added for session state compatibility

        # Application du barème des sources [1]
        if age < 40 or age >= 70:
            score_total += 1
            details.append("Âge hors cible (<40 ou ≥70 ans) : +1 pt")
        
        if acr in ["ACR 4", "ACR 5"]:
            score_total += 3
            details.append("ACR 4/5 : +3 pts")
        
        if taille > 2:
            score_total += 1
            details.append("Taille > 2 cm : +1 pt")
        
        if contours == "Irréguliers":
            score_total += 2
            details.append("Contours irréguliers : +2 pts")
        
        if calcifications == "Présentes":
            score_total += 1
            details.append("Calcifications présentes : +1 pt")
        
        # On considère souvent Type C et D comme "Densité élevée" [1]
        if densite in ["Type C (Hétérogène)", "Type D (Dense)"]:
            score_total += 1
            details.append(f"Densité élevée ({densite.split('(')[0]}) : +1 pt")

        # Affichage du score et de la stratification du risque [2]
        st.subheader(f"Score Total : {score_total}")

        risk_level = ""
        risk_color = "black"

        if score_total <= 3:
            st.success("Niveau de risque : **Risque faible**")
            risk_level = "Faible"
            risk_color = "green"
        elif 4 <= score_total <= 6:
            st.warning("Niveau de risque : **Risque intermédiaire**")
            risk_level = "Intermédiaire"
            risk_color = "orange"
        else:
            st.error("Niveau de risque : **Risque élevé**")
            risk_level = "Élevé"
            risk_color = "red"

        # Mention légale obligatoire selon les sources [4]
        st.info("Avertissement : Cet outil est une aide à la décision. Il ne remplace pas une biopsie ou le jugement clinique.")
        
        # --- Save to Session State for Export/Visu ---
        st.session_state['patient_result'] = {
            'date': datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            'inputs': {
                'Age': age,
                'ACR': acr,
                'Taille': f"{taille} cm",
                'Contours': contours,
                'Calcifications': calcifications,
                'Densité': densite
            },
            'score': score_total,
            'details': details,
            'risk': risk_level
        }


