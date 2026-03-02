import streamlit as st
import matplotlib.pyplot as plt

def app():
    st.header("📊 Visualisation du Risque")

    if 'patient_result' not in st.session_state:
        st.warning("Aucune évaluation en cours. Veuillez d'abord remplir le formulaire dans 'Évaluation de la Patiente'.")
        return

    result = st.session_state['patient_result']
    score = result.get('score', 0)
    score_max = result.get('score_max', 16)
    
    st.write(f"### Score calculé : {score} / {score_max}")
    
    # Simple Gauge using Matplotlib
    fig, ax = plt.subplots(figsize=(8, 2))
    
    # Define zones for 16 points scale
    # 0-5: Low (Green), 6-10: Intermediate (Orange), 11-16: High (Red)
    
    # Draw bars
    ax.barh(0, 6, left=0, color='green', height=0.5, label='Faible') # 0-5
    ax.barh(0, 5, left=6, color='orange', height=0.5, label='Intermédiaire') # 6-10
    ax.barh(0, 6, left=11, color='red', height=0.5, label='Élevé') # 11-16
    
    # Add marker for patient score
    ax.plot([score], [0], marker='v', markersize=15, color='black', linestyle='None')
    ax.text(score, 0.4, "Votre Patiente", ha='center', fontweight='bold')
    
    # Formatting
    ax.set_xlim(0, 17) # Extended to 17 to cover score 16 properly
    ax.set_ylim(-1, 1)
    ax.set_yticks([])
    ax.set_xticks(range(18))
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.spines['bottom'].set_visible(True)
    
    # Legend manually
    st.pyplot(fig)
    
    st.markdown("""
    *   🟩 **0 - 5** : Risque Faible
    *   🟧 **6 - 10** : Risque Intermédiaire
    *   🟥 **11+** : Risque Élevé
    """)
    
    st.success(f"Risque identifié : **{result['risk']}**")
