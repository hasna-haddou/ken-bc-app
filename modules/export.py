import streamlit as st
import datetime
import io

def app():
    st.header("💾 Exporter le Rapport")

    if 'patient_result' not in st.session_state:
        st.warning("Aucune donnée à exporter. Veuillez faire une évaluation patient.")
        return

    result = st.session_state['patient_result']

    st.write("### Récapitulatif du Rapport")
    
    report_text = f"""
    RAPPORT DIAGNOSTIQUE KEN-BC
    ---------------------------
    Date : {result['date']}
    
    INFORMATIONS CLINIQUES :
    - Age : {result['inputs']['Age']} ans
    - Classification ACR : {result['inputs']['ACR']}
    - Taille lésion : {result['inputs']['Taille']}
    - Contours : {result['inputs']['Contours']}
    - Calcifications : {result['inputs']['Calcifications']}
    - Densité : {result['inputs']['Densité']}
    
    RÉSULTATS :
    - Score KEN-BC : {result['score']} / {result.get('score_max', 16)}
    - Niveau de Risque : {result['risk'].upper()}
    
    DÉTAILS DU SCORE :
    {chr(10).join(['- ' + d for d in result['details']]) if result['details'] else "- Aucun facteur de risque majeur"}
    
    AVERTISSEMENT :
    Ce document est une aide à la décision générée automatiquement.
    Il ne remplace pas un diagnostic médical confirmé.
    """
    
    st.text_area("Aperçu", report_text, height=400)
    
    st.download_button(
        label="📄 Télécharger le Rapport (TXT)",
        data=report_text,
        file_name=f"Rapport_KENBC_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.txt",
        mime="text/plain"
    )
    
    st.info("Pour une impression PDF, vous pouvez utiliser la fonction 'Imprimer en PDF' de votre navigateur sur cet écran.")
