import streamlit as st

def app():
    st.header("📚 Aide & Méthodologie")
    
    st.markdown("""
    ### 📌 À propos de KEN-BC Predictor
    Cette application a été développée dans le cadre d'un Projet de Fin d'Études (PFE) visant à optimiser le diagnostic 
    du cancer du sein chez les populations hors cible de dépistage organisé (<40 ans et ≥70 ans).
    
    ### 🛠️ Méthodologie
    
    #### 1. Préparation des Données
    *   **Nettoyage** : Traitement des valeurs manquantes (imputation par médiane/mode) et suppression des doublons.
    *   **Encodage** : Transformation des variables catégorielles en valeurs numériques pour l'analyse.
    
    #### 2. Modélisation
    L'application permet de tester plusieurs algorithmes :
    *   **Régression Logistique** : Idéal pour obtenir un score de risque et interpréter les coefficients (Odds Ratios).
    *   **Arbre de Décision** : Utile pour visualiser les règles de décision.
    *   **Random Forest** : Méthode d'ensemble pour maximiser la performance prédictive (Souvent utilisé comme benchmark).
    
    #### 3. Validation
    Les performances sont évaluées sur un jeu de test indépendant (30% des données) via :
    *   **Précision, Sensibilité, Spécificité**.
    *   **Courbe ROC et AUC** pour évaluer la capacité discriminante du modèle.
    
    ### 📝 Citation Scientifique
    Pour votre rapport, vous pouvez utiliser la mention suivante :
    > _« Le modèle prédictif KEN-BC a été développé exclusivement à partir des variables disponibles dans la base de données clinique, permettant d’estimer le risque de cancer du sein chez les femmes hors cible de dépistage. »_
    
    ### 📞 Contact
    Développé par **Hasna** - KEN-BC Project.
    """)
