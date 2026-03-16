import pandas as pd
import streamlit as st

# ==========================================
# 🔑 BASE DE DONNÉES UTILISATEURS (SIMULÉE)
# ==========================================
UTILISATEURS = {
    "hugo": {"mdp": "cgp2026", "nom": "Hugo Dubourg", "cabinet": "Dubourg Patrimoine"},
    "associe": {"mdp": "partner2026", "nom": "Jean Associé", "cabinet": "Cabinet Partenaire"}
}

# ==========================================
# 🛠️ FONCTIONS UTILES
# ==========================================
def formater_euro(montant):
    return f"{montant:,.0f} €".replace(",", " ")

# ==========================================
# 🧠 MÉMOIRE DE SESSION
# ==========================================
if 'user_info' not in st.session_state:
    st.session_state['user_info'] = None

st.set_page_config(page_title="ValoriCGP Pro", layout="wide")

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
# 📊 INTERFACE CLIENT (SI CONNECTÉ)
# ==========================================
else:
    info = st.session_state['user_info']
    
    # --- SIDEBAR ---
    st.sidebar.title(f"💼 {info['cabinet']}")
    st.sidebar.write(f"Utilisateur : {info['nom']}")
    if st.sidebar.button("🚪 Déconnexion"):
        st.session_state['user_info'] = None
        st.rerun()

    st.sidebar.divider()
    st.sidebar.subheader("1️⃣ Relevés Assureurs")
    choix_assureur = st.sidebar.selectbox("Partenaire :", ["Standard", "Format Generali", "Format Suravenir"])
    fichier_commissions = st.sidebar.file_uploader("📂 Charger Commissions", type=["xlsx"])

    st.sidebar.subheader("2️⃣ Facturation Cabinet")
    fichier_honoraires = st.sidebar.file_uploader("📂 Charger Honoraires", type=["xlsx"])

    st.sidebar.divider()
    st.sidebar.subheader("🤝 Paramètres M&A")
    m_com = st.sidebar.slider("Multiple Commissions", 1.0, 5.0, 3.0, 0.1)
    m_hono = st.sidebar.slider("Multiple Honoraires", 1.0, 3.0, 1.5, 0.1)

    # --- MAIN CONTENT ---
    st.title(f"Tableau de bord : {info['cabinet']}")
    
    onglet_global, onglet_com, onglet_hono = st.tabs(["🌍 Vision Consolidée", "📈 Commissions", "💼 Honoraires"])
    
    total_frais = 0
    total_hono = 0

    with onglet_com:
        if fichier_commissions:
            df = pd.read_excel(fichier_commissions)
            # Logique Parser
            if choix_assureur == "Format Generali":
                df = df.rename(columns={"Commissions_Nettes": "Frais_Gestion", "Valorisation": "Encours", "Produit_Generali": "Type_Contrat"})
            elif choix_assureur == "Format Suravenir":
                df = df.rename(columns={"Retrocessions": "Frais_Gestion", "Montant_Investi": "Encours", "Support": "Type_Contrat"})
            else:
                df = df.rename(columns={"Frais": "Frais_Gestion", "Montant Total": "Encours", "Produit": "Type_Contrat"})
            
            if 'Frais_Gestion' in df.columns:
                total_frais = df['Frais_Gestion'].sum()
                st.metric("Total Commissions", formater_euro(total_frais))
                st.dataframe(df, hide_index=True)

    with onglet_hono:
        if fichier_honoraires:
            df_h = pd.read_excel(fichier_honoraires)
            df_h = df_h.rename(columns={"Montant": "Montant_HT", "Mission": "Type_Mission"})
            if 'Montant_HT' in df_h.columns:
                total_hono = df_h['Montant_HT'].sum()
                st.metric("Total Honoraires", formater_euro(total_hono))
                st.dataframe(df_h, hide_index=True)

    with onglet_global:
        val_total = (total_frais * m_com) + (total_hono * m_hono)
        st.header("Analyse Consolidée")
        c1, c2 = st.columns(2)
        c1.metric("CA Total", formater_euro(total_frais + total_hono))
        c2.metric("Valorisation Cabinet", formater_euro(val_total))
        
        if val_total > 0:
            st.success(f"Estimation M&A pour {info['cabinet']} : {formater_euro(val_total)}")