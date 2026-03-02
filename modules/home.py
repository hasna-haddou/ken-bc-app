import streamlit as st

def app():
    # Design HTML/CSS injection using global SCRP palette variables
    st.markdown("""
    <style>
        .container {
            width: 90%;
            margin: 10px auto;
        }

        /* Header logic using global vars */
        .header {
            border-left: 6px solid var(--rose-accent);
            padding-left: 20px;
            margin-bottom: 40px;
        }

        .header h1 {
            margin: 0;
            font-size: 32px;
            font-weight: 700;
            color: var(--gris-titre);
        }

        .header h2 {
            margin: 5px 0 0 0;
            font-size: 18px;
            font-weight: 400;
            color: var(--gris-texte);
            font-style: italic;
        }

        /* Presentation Box */
        .presentation {
            background: var(--carte-blanc);
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            margin-bottom: 40px;
            border: 1px solid var(--bordure-carte);
        }

        .presentation h3 {
            margin-top: 0;
            color: var(--rose-accent);
            font-size: 22px;
        }

        .presentation p {
            line-height: 1.6;
            color: var(--gris-texte);
        }

        /* Modules Grid */
        .modules-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 25px;
        }

        .module-card {
            background: var(--carte-blanc);
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            transition: 0.3s ease;
            border: 1px solid var(--bordure-carte);
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
        }

        .module-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            border-color: var(--rose-accent);
        }

        .module-card h4 {
            margin-top: 0;
            font-size: 18px;
            color: var(--gris-titre);
            margin-bottom: 12px;
        }

        .module-card p {
            font-size: 14px;
            color: var(--gris-texte);
            margin: 0;
            line-height: 1.5;
        }

        /* Footer */
        .footer {
            text-align: center;
            margin-top: 60px;
            padding-top: 20px;
            border-top: 1px solid var(--bordure-carte);
            font-size: 12px;
            color: #888;
        }
    </style>

    <div class="container">
        <div class="header">
            <h1>Modèle SCRP</h1>
            <h2>Stratification Clinico-Radiopathologique du Cancer du Sein</h2>
        </div>

        <div class="presentation border-accent">
            <h3>Présentation du modèle SCRP</h3>
            <p>
            Le modèle SCRP est un outil d’aide à la décision destiné à optimiser la 
            stratification pronostique des patientes atteintes de cancer du sein. 
            Il intègre des variables cliniques, radiologiques et anatomopathologiques 
            afin d’améliorer la précision de l’évaluation du risque.
            </p>
        </div>

        <div class="modules-grid">
            <div class="module-card">
                <h4 class="accent">Collecte des données</h4>
                <p>Saisie sécurisée et intégration des variables cliniques et radiologiques.</p>
            </div>

            <div class="module-card">
                <h4 class="accent">Visualisation clinique</h4>
                <p>Tableau de bord synthétique pour l’analyse des paramètres médicaux.</p>
            </div>

            <div class="module-card">
                <h4 class="accent">Calcul du score SCRP</h4>
                <p>Algorithme de stratification et estimation du niveau de risque.</p>
            </div>

            <div class="module-card">
                <h4 class="accent">Génération du rapport</h4>
                <p>Production automatisée d’un compte rendu structuré et exportable.</p>
            </div>
        </div>

        <div class="footer">
            Version 1.0 — Développé dans le cadre d’un travail de recherche universitaire<br>
            🎗 Projet KEN-BC 2024-2025
        </div>
    </div>
    """, unsafe_allow_html=True)
