import pandas as pd
import streamlit as st
from fpdf import FPDF
import os

# ==========================================
# 🔑 BASE DE DONNÉES UTILISATEURS
# ==========================================
UTILISATEURS = {
    "hugo": {"mdp": "cgp2026", "nom": "Hugo Dubourg", "cabinet": "Dubourg Patrimoine"},
    "associe": {"mdp": "partner2026", "nom": "Jean Associé", "cabinet": "Cabinet Partenaire"}
}

# ==========================================
# 🛠️ FONCTIONS OUTILS (NETTOYAGE, FORMATAGE, PDF)
# ==========================================
def nettoyer_donnees(df):
    df = df.dropna(how='all')
    df.columns = df.columns.astype(str).str.strip()
    for col in df.columns:
        if 'Montant' in col or 'Frais' in col or 'Encours' in col or 'Valorisation' in col:
            df[col] = df[col].astype(str).str.replace('€', '').str.replace(' ', '').str.replace('\xa0', '').str.replace(',', '.')
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    return df

def formater_euro(montant):
    return f"{montant:,.0f} €".replace(",", " ")

def formater_pourcentage(valeur):
    return f"{valeur:.1f} %"

# --- LA NOUVELLE USINE À PDF ---
def generer_pdf(nom_cabinet, ca_total, val_com, val_hono, val_totale):
    # On crée le document
    pdf = FPDF()
    pdf.add_page()
    
    # Titre
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, f"Rapport Confidentiel M&A - {nom_cabinet}", ln=True, align='C')
    pdf.ln(10) # Saut de ligne
    
    # Corps du texte (On utilise le mot 'Euros' pour éviter les bugs de symboles sur certains serveurs)
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Chiffre d'Affaires Global Consolide : {ca_total:,.0f} Euros", ln=True)
    pdf.cell(0, 10, f"Valorisation du pole Commissions : {val_com:,.0f} Euros", ln=True)
    pdf.cell(0, 10, f"Valorisation du pole Honoraires : {val_hono:,.0f} Euros", ln=True)
    
    pdf.ln(10)
    # Résultat final en gras
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, f"VALORISATION TOTALE ESTIMEE : {val_totale:,.0f} Euros", ln=True)
    
    # On sauvegarde temporairement le fichier
    nom_fichier = "Rapport_Valorisation.pdf"
    pdf.output(nom_fichier)
    return nom_fichier

# ==========================================
# 🧠 MÉMOIRE DE SESSION
# ==========================================
if 'user_info' not in st.session_state:
    st.session_state['user_info'] = None

st.set_page_config(page_title="ValoriCGP Pro - Premium", layout="wide")

# ==========================================
# 🔒 PORTAIL DE CONNEXION
# ==========================================
if st.session_state['user_info'] is None:
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.title("🏛️ ValoriCGP Pro")
        st.subheader("Accès Sécurisé")
        user_input = st.text_input("Identifiant")
        pw_input = st.text_input("Mot de passe", type="password")
        if st.button("Se connecter", type="primary"):
            if user_input in UTILISATEURS and UTILISATEURS[user_input]["mdp"] == pw_input:
                st.session_state['user_info'] = UTILISATEURS[user_input]
                st.rerun()
            else:
                st.error("Identifiant ou mot de passe incorrect.")

# ==========================================
# 📊 INTERFACE CLIENT
# ==========================================
else:
    info = st.session_state['user_info']
    st.sidebar.title(f"💼 {info['cabinet']}")
    if st.sidebar.button("🚪 Déconnexion"):
        st.session_state['user_info'] = None
        st.rerun()

    st.sidebar.divider()
    choix_assureur = st.sidebar.selectbox("Partenaire :", ["Standard", "Format Generali", "Format Suravenir"])
    fichier_com = st.sidebar.file_uploader("📂 Commissions", type=["xlsx"])
    fichier_hono = st.sidebar.file_uploader("📂 Honoraires", type=["xlsx"])

    st.sidebar.divider()
    m_com = st.sidebar.slider("Multiple Commissions", 1.0, 5.0, 3.0, 0.1)
    m_hono = st.sidebar.slider("Multiple Honoraires", 1.0, 3.0, 1.5, 0.1)

    st.title(f"Tableau de bord : {info['cabinet']}")
    
    onglet_global, onglet_com, onglet_hono, onglet_analyse = st.tabs([
        "🌍 Consolidé", "📈 Commissions", "💼 Honoraires", "🧠 Analyse Stratégique"
    ])
    
    total_frais = 0
    total_hono = 0
    df_com_propre = None

    with onglet_com:
        if fichier_com:
            df = pd.read_excel(fichier_com)
            df = nettoyer_donnees(df)
            if choix_assureur == "Format Generali":
                df = df.rename(columns={"Commissions_Nettes": "Frais_Gestion", "Valorisation": "Encours", "Produit_Generali": "Type_Contrat"})
            elif choix_assureur == "Format Suravenir":
                df = df.rename(columns={"Retrocessions": "Frais_Gestion", "Montant_Investi": "Encours", "Support": "Type_Contrat"})
            else:
                df = df.rename(columns={"Frais": "Frais_Gestion", "Montant Total": "Encours", "Produit": "Type_Contrat"})
            
            if 'Frais_Gestion' in df.columns:
                total_frais = df['Frais_Gestion'].sum()
                df_com_propre = df
                st.metric("Total Commissions", formater_euro(total_frais))
                st.dataframe(df, hide_index=True)

    with onglet_hono:
        if fichier_hono:
            df_h = pd.read_excel(fichier_hono)
            df_h = nettoyer_donnees(df_h)
            df_h = df_h.rename(columns={"Montant": "Montant_HT", "Mission": "Type_Mission"})
            if 'Montant_HT' in df_h.columns:
                total_hono = df_h['Montant_HT'].sum()
                st.metric("Total Honoraires", formater_euro(total_hono))
                st.dataframe(df_h, hide_index=True)

    with onglet_global:
        val_com = total_frais * m_com
        val_hono = total_hono * m_hono
        val_total = val_com + val_hono
        ca_total = total_frais + total_hono
        
        c1, c2 = st.columns(2)
        c1.metric("CA Global", formater_euro(ca_total))
        c2.metric("Valorisation Cabinet", formater_euro(val_total))
        
        if val_total > 0:
            st.success(f"💎 VALORISATION TOTALE : {formater_euro(val_total)}")
            st.divider()
            
            # --- LE FAMEUX BOUTON D'EXPORT PDF ---
            st.subheader("📄 Exporter le Bilan")
            chemin_pdf = generer_pdf(info['cabinet'], ca_total, val_com, val_hono, val_total)
            
            with open(chemin_pdf, "rb") as pdf_file:
                st.download_button(
                    label="📥 Télécharger le Rapport Officiel (PDF)",
                    data=pdf_file,
                    file_name=f"Rapport_ValoriCGP_{info['cabinet']}.pdf",
                    mime="application/pdf",
                    type="primary"
                )

    with onglet_analyse:
        st.header("🧠 Analyse de la Rentabilité (Loi de Pareto)")
        if df_com_propre is not None and 'Type_Contrat' in df_com_propre.columns:
            df_pareto = df_com_propre.groupby('Type_Contrat')['Frais_Gestion'].sum().reset_index()
            df_pareto = df_pareto.sort_values(by='Frais_Gestion', ascending=False)
            df_pareto['% du CA'] = (df_pareto['Frais_Gestion'] / total_frais) * 100
            
            df_pareto_affichage = df_pareto.copy()
            df_pareto_affichage['Frais_Gestion'] = df_pareto_affichage['Frais_Gestion'].apply(formater_euro)
            df_pareto_affichage['% du CA'] = df_pareto_affichage['% du CA'].apply(formater_pourcentage)
            
            st.bar_chart(df_pareto.set_index('Type_Contrat')['Frais_Gestion'])
            st.dataframe(df_pareto_affichage, use_container_width=True, hide_index=True)
        else:
            st.info("👈 Veuillez charger un fichier de commissions pour afficher l'analyse stratégique.")