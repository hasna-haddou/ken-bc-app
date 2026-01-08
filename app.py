import streamlit as st
import os

# Config must be the first Streamlit command
st.set_page_config(
    page_title="KEN-BC Diagnostic Support Model",
    page_icon="🎗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #e91e63;
        text-align: center;
        font-weight: bold;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        font-weight: bold;
    }
    .sidebar-text {
        font-size: 1.1rem;
    }
    /* Customize sidebar */
    [data-testid="stSidebar"] {
        background-color: #f8f9fa;
        border-right: 1px solid #dee2e6;
    }
</style>
""", unsafe_allow_html=True)

# Function to clear session state if needed (optional)
def clear_session_state():
    for key in st.session_state.keys():
        del st.session_state[key]

# Navigation
st.sidebar.image("https://img.icons8.com/color/96/pink-ribbon--v1.png", width=80)
st.sidebar.title("KEN-BC Diagnostic Support Model")
st.sidebar.info("Aide au diagnostic du cancer du sein (Femmes <40 ans et ≥70 ans)")

# Navigation selection
page = st.sidebar.radio(
    "Navigation",
    [
        "Accueil",
        "Évaluation de la Patiente",
        "Visualiser les résultats",
        "Exporter les résultats",
        "Aide & Méthodologie"
    ]
)

st.sidebar.markdown("---")
st.sidebar.write("© 2026 KEN-BC Team")

# Module Imports (Lazy loading to avoid circular imports if any, keeping it clean)
def load_module(module_name):
    try:
        if module_name == "Accueil":
            from modules import home
            home.app()
        elif module_name == "Évaluation de la Patiente":
            from modules import clinical_score
            clinical_score.app()
        elif module_name == "Visualiser les résultats":
            from modules import visualization
            visualization.app()
        elif module_name == "Exporter les résultats":
            from modules import export
            export.app()
        elif module_name == "Aide & Méthodologie":
            from modules import help
            help.app()
    except ImportError as e:
        st.error(f"Erreur lors du chargement du module : {e}")
        st.info("Veuillez vous assurer que tous les fichiers modules sont présents dans le dossier 'modules'.")

if __name__ == "__main__":
    load_module(page)
