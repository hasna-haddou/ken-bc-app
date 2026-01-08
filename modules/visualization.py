import streamlit as st
import matplotlib.pyplot as plt

def app():
    st.header("📊 Visualisation du Risque")

    if 'patient_result' not in st.session_state:
        st.warning("Aucune évaluation en cours. Veuillez d'abord remplir le formulaire dans 'Évaluation de la Patiente'.")
        return

    result = st.session_state['patient_result']
    score = result['score']
    
    st.write(f"### Score calculé : {score} / 9")
    
    # Simple Gauge using Matplotlib
    fig, ax = plt.subplots(figsize=(6, 2))
    
    # Define zones
    # 0-2: Low (Green), 3-5: Intermediate (Orange), 6-9: High (Red)
    # Total range 0-9
    
    # Draw bars
    ax.barh(0, 4, left=0, color='green', height=0.5, label='Faible') # 0, 1, 2, 3 (4 units)
    ax.barh(0, 3, left=4, color='orange', height=0.5, label='Intermédiaire') # 4, 5, 6 (3 units)
    ax.barh(0, 3, left=7, color='red', height=0.5, label='Élevé') # 7, 8, 9 (3 units)
    
    # Add marker for patient score
    # Center of unit: x + 0.5? No, just x.
    ax.plot([score], [0], marker='v', markersize=15, color='black', linestyle='None')
    ax.text(score, 0.4, "Votre Patiente", ha='center', fontweight='bold')
    
    # Formatting
    ax.set_xlim(0, 10) # Extended to 10 to cover score 9 properly
    ax.set_ylim(-1, 1)
    ax.set_yticks([])
    ax.set_xticks(range(11))
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.spines['bottom'].set_visible(True)
    
    # Legend manually
    st.pyplot(fig)
    
    st.markdown("""
    *   🟩 **0 - 3** : Risque Faible
    *   🟧 **4 - 6** : Risque Intermédiaire
    *   🟥 **7+** : Risque Élevé
    """)
    
    st.success(f"Risque identifié : **{result['risk']}**")
