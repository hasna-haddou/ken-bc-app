import datetime
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4

def generate_pdf(patient_id, score, categorie):
    """
    Génère un fichier PDF contenant le score SCRP d'un patient.
    """
    file_name = f"Score_SCRP_{patient_id}.pdf"
    doc = SimpleDocTemplate(file_name, pagesize=A4)
    elements = []

    styles = getSampleStyleSheet()
    
    # Titre principal
    title_style = ParagraphStyle(
        'MainTitle',
        parent=styles['Title'],
        fontSize=24,
        textColor=colors.hexColor("#C2185B"),
        spaceAfter=30
    )
    
    elements.append(Paragraph("Compte Rendu - Score SCRP", title_style))
    elements.append(Spacer(1, 0.2 * inch))

    # Informations du Patient dans un tableau pour une meilleure présentation
    data = [
        ["Identifiant patient :", str(patient_id)],
        ["Score SCRP :", str(score)],
        ["Catégorie de risque :", str(categorie)],
        ["Date de génération :", datetime.date.today().strftime("%d/%m/%Y")]
    ]
    
    t = Table(data, colWidths=[2 * inch, 3 * inch])
    t.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('TEXTCOLOR', (0,0), (0,-1), colors.hexColor("#6B7280")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
    ]))
    
    elements.append(t)
    elements.append(Spacer(1, 0.5 * inch))

    # Message d'avertissement
    warning_style = ParagraphStyle(
        'Warning',
        parent=styles['Italic'],
        fontSize=10,
        textColor=colors.grey,
        alignment=1 # Center
    )
    
    elements.append(Paragraph("Outil d'aide à la décision - Ne remplace pas le jugement clinique.", warning_style))
    elements.append(Paragraph("Données issues de la plateforme SCRP – Projet KEN-BC.", warning_style))

    doc.build(elements)

    return file_name
