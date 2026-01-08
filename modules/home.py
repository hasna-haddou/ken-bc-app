import streamlit as st

def app():
    st.markdown("<h1 class='main-header'>KEN-BC Diagnostic Support Model 🎗️</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: #555;'>Prédicteur du Cancer du Sein (Hors Cible Dépistage)</h3>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.image("https://img.icons8.com/clouds/500/hospital.png", caption="KEN-BC Predictor")
        
    with col2:
        st.write("### Bienvenue sur l'application KEN-BC Diagnostic Support Model")
        st.write("""
        Cette application a été conçue pour aider au diagnostic du cancer du sein chez les femmes **de moins de 40 ans et de 70 ans et plus**,
        une population souvent exclue des programmes de dépistage systématique.
        
        **Objectifs de l'application :**
        *   📥 **Importer** vos bases de données cliniques.
        *   🧹 **Nettoyer** et prétraiter les données automatiquement.
        *   🤖 **Créer** et entraîner des modèles prédictifs (Régression Logistique, etc.).
        *   📊 **Visualiser** les performances et les résultats.
        *   💾 **Exporter** les rapports pour votre thèse ou usage clinique.
        """)
        
        st.info("👈 Utilisez le menu latéral pour naviguer entre les différentes étapes.")
