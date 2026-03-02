import pandas as pd
import sys
import os

# Add the application directory to path
sys.path.append(r"c:\Users\acer2\OneDrive\Desktop\application")

from modules.clinical_score import calcul_score_risque, interpretation_risque

def test_scoring():
    # Dummy row 1: Low risk
    row1 = {
        "Age": 30,
        "classification ACR": 3,
        "Taille de la tumeur": 5,
        "Forme de l'anomalie SD": "régulier",
        "Foyers Calcifications SD": "Non",
        "Densité SD": "A",
        "Palpation SD": "négative",
        "ADPA SD": "Non"
    }
    
    score1, details1, _ = calcul_score_risque(row1)
    risk1, _, _ = interpretation_risque(score1)
    print(f"Test 1 - Score: {score1}, Risk: {risk1}")
    print(f"Details: {details1}")

    # Dummy row 2: High risk
    row2 = {
        "Age": 40, # +1
        "classification ACR": 5, # +4
        "Taille de la tumeur": 25, # +2
        "Forme de l'anomalie SD": "irréguliers", # +2
        "Foyers Calcifications SD": "suspectes", # +2
        "Densité SD": "D", # +1
        "Palpation SD": 1, # +2 (nodule_sd: lambda x: 2 if x == 1 or ...)
        "ADPA SD": 1 # +2
    }
    
    score2, details2, _ = calcul_score_risque(row2)
    risk2, _, _ = interpretation_risque(score2)
    print(f"\nTest 2 - Score: {score2}, Risk: {risk2}")
    print(f"Details: {details2}")

if __name__ == "__main__":
    test_scoring()
