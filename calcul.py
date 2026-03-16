import pandas as pd
import streamlit as st

# ==========================================
# 🛠️ FONCTION DE FORMATAGE
# ==========================================
def formater_euro(montant):
    return f"{montant:,.0f} €".replace(",", " ")

# ==========================================
# 🧠 GESTION DE LA MÉMOIRE (SESSION STATE)
# ==========================================
# 1. On crée la variable pour savoir si le client est connecté
if 'connecte' not in st.session_state:
    st.session_state['connecte'] = False

# 2. On crée le "carnet de notes" pour sauvegarder l'historique des valorisations
if 'historique' not in st.session_state:
    st.session_state['historique'] = []

st.set_page_config(page_title="SaaS CGP - Sécurisé", layout="wide")

# ==========================================
# 🔒 PAGE DE CONNEXION (SÉCURITÉ)
# ==========================================
if not st.session_state['connecte']:
    # Centrer le formulaire de connexion
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("🔒 Portail Sécurisé")
        st.write("Veuillez vous identifier pour accéder au logiciel ValoriCGP.")
        
        # Champs de saisie
        identifiant = st.text_input("Identifiant Cabinet")
        mot_de_passe = st.text_input("Mot de passe", type="password") # Masque les caractères
        
        if st.button("Se Connecter", type="primary"):
            # Le "Videur" vérifie le mot de passe (Ici, admin et 1234 pour le test)
            if identifiant == "admin" and mot_de_passe == "1234":
                st.session_state['connecte'] = True
                st.rerun() # Rafraîchit la page pour faire disparaître le portail
            else:
                st.error("Identifiant ou mot de passe incorrect.")
                
# ==========================================
# 📊 LE TABLEAU DE BORD (SI CONNECTÉ)
# ==========================================
else:
    # --- LA BARRE LATÉRALE ---
    st.sidebar.title("⚙️ Panneau de Contrôle")
    
    # BOUTON DE DÉCONNEXION
    if st.sidebar.button("🚪 Se déconnecter"):
        st.session_state['connecte'] = False
        st.session_state['historique'] = [] # On efface l'historique par sécurité
        st.rerun()
        
    st.sidebar.divider()
    st.sidebar.subheader("1️⃣ Relevés Assureurs")
    choix_assureur = st.sidebar.selectbox("Partenaire :", ["Standard", "Format Generali", "Format Suravenir"])
    fichier_commissions = st.sidebar.file_uploader("📂 Chargez le fichier assureur", type=["xlsx"])

    st.sidebar.divider()
    st.sidebar.subheader("2️⃣ Facturation Cabinet")
    fichier_honoraires = st.sidebar.file_uploader("📂 Chargez le fichier honoraires", type=["xlsx"])

    st.sidebar.divider()
    st.sidebar.subheader("🤝 Paramètres M&A")
    multiple_com = st.sidebar.slider("Multiple Commissions", 1.0, 5.0, 3.0, 0.1)
    multiple_hono = st.sidebar.slider("Multiple Honoraires", 1.0, 3.0, 1.5, 0.1)

    # --- L'ÉCRAN PRINCIPAL ---
    st.title("🏛️ Plateforme de Pilotage Global du Cabinet")
    st.write("Connecté en tant que : **Administrateur**")
    st.divider()

    onglet_global, onglet_com, onglet_hono, onglet_historique = st.tabs([
        "🌍 Vision Consolidée", "📈 Commissions", "💼 Honoraires", "💾 Historique (Mémoire)"
    ])

    total_frais_gestion = 0
    total_honoraires = 0

    with onglet_com:
        if fichier_commissions is not None:
            df_com = pd.read_excel(fichier_commissions)
            if choix_assureur == "Format Generali":
                df_com = df_com.rename(columns={"Commissions_Nettes": "Frais_Gestion", "Valorisation": "Encours", "Produit_Generali": "Type_Contrat"})
            elif choix_assureur == "Format Suravenir":
                df_com = df_com.rename(columns={"Retrocessions": "Frais_Gestion", "Montant_Investi": "Encours", "Support": "Type_Contrat"})
            else:
                df_com = df_com.rename(columns={"Frais": "Frais_Gestion", "Montant Total": "Encours", "Produit": "Type_Contrat"})
                
            if 'Frais_Gestion' in df_com.columns and 'Encours' in df_com.columns:
                total_frais_gestion = df_com['Frais_Gestion'].sum()
                st.subheader("Analyse des Commissions")
                st.metric("Total Encours", formater_euro(df_com['Encours'].sum()))
                st.metric("Frais de Gestion", formater_euro(total_frais_gestion))
            else:
                st.error("Échec du Parser. Mauvais partenaire sélectionné.")

    with onglet_hono:
        if fichier_honoraires is not None:
            df_hono = pd.read_excel(fichier_honoraires)
            df_hono = df_hono.rename(columns={"Montant": "Montant_HT", "Mission": "Type_Mission"})
            if 'Montant_HT' in df_hono.columns:
                total_honoraires = df_hono['Montant_HT'].sum()
                st.metric("Total Honoraires", formater_euro(total_honoraires))

    with onglet_global:
        st.header("🤝 Valorisation Complexe (M&A)")
        val_commissions = total_frais_gestion * multiple_com
        val_honoraires = total_honoraires * multiple_hono
        val_totale = val_commissions + val_honoraires
        
        st.success(f"💶 VALORISATION GLOBALE : {formater_euro(val_totale)}")
        
        # --- NOUVEAUTÉ : LE BOUTON DE SAUVEGARDE EN MÉMOIRE ---
        if val_totale > 0:
            if st.button("💾 Sauvegarder cette simulation dans l'historique"):
                nouvelle_sauvegarde = {
                    "Multiple Commissions": f"x{multiple_com}",
                    "Multiple Honoraires": f"x{multiple_hono}",
                    "Valorisation Calculée": formater_euro(val_totale)
                }
                # On ajoute cette simulation au carnet de notes de la session
                st.session_state['historique'].append(nouvelle_sauvegarde)
                st.success("✅ Simulation enregistrée avec succès ! Allez voir l'onglet Historique.")

    # --- NOUVEAUTÉ : L'ONGLET HISTORIQUE ---
    with onglet_historique:
        st.header("🗄️ Historique de vos simulations")
        st.write("Cette page agit comme une base de données temporaire. Comparez vos différents scénarios M&A.")
        
        if len(st.session_state['historique']) == 0:
            st.info("Aucune simulation sauvegardée pour le moment.")
        else:
            # On transforme notre carnet de notes en un beau tableau Excel
            df_historique = pd.DataFrame(st.session_state['historique'])
            st.dataframe(df_historique, use_container_width=True, hide_index=True)