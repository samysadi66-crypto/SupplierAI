"""Démonstration publique : données fictives, sans stockage ni import."""
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="SupplierAI | Analyse des prix fournisseurs", page_icon="📊", layout="wide")

st.markdown("""<style>
    [data-testid="stSidebar"] { background: #10243d; }
    [data-testid="stSidebar"] * { color: #f3f7fc; }
    [data-testid="stMetric"] { background: white; border: 1px solid #e3ebf2;
      padding: 18px; border-radius: 14px; }
    .stApp { color: #152b46; background: #f4f7fb; }
    h1, h2, h3 { color: #102b49; }
    .tag { color: #168a67; font-size: .8rem; font-weight: 700; letter-spacing: .08em; }
</style>""", unsafe_allow_html=True)

# Ces exemples sont écrits dans le programme : ils ne viennent d'aucune entreprise.
achats = pd.DataFrame([
    ("Atlas Fournitures", "Papier A4", 24.0, 27.6),
    ("Atlas Fournitures", "Cartouches d'encre", 85.0, 80.0),
    ("Nova Industrie", "Gants de protection", 18.5, 21.0),
    ("Nova Industrie", "Lunettes de sécurité", 12.0, 10.8),
    ("Éco Emballages", "Cartons recyclés", 32.0, 36.0),
    ("Éco Emballages", "Ruban adhésif", 8.0, 8.0),
], columns=["Fournisseur", "Produit", "Ancien prix (€)", "Nouveau prix (€)"])
achats["Variation (%)"] = ((achats["Nouveau prix (€)"] - achats["Ancien prix (€)"]) / achats["Ancien prix (€)"] * 100).round(2)
achats["Statut"] = achats["Variation (%)"].map(lambda x: "Hausse" if x > 0 else "Économie" if x < 0 else "Stable")

with st.sidebar:
    st.markdown("## ◈ SupplierAI")
    st.caption("Démonstration publique")
    page = st.radio("Navigation", ["Accueil", "Tableau de bord", "Tester une variation", "À propos"], key="navigation")
    st.divider()
    st.caption("Exemples fictifs · Aucune donnée d'achat sauvegardée")

st.markdown('<div class="tag">SUPPLIERAI · DÉMONSTRATION</div>', unsafe_allow_html=True)

if page == "Accueil":
    st.title("Comprenez les variations de prix de vos fournisseurs")
    st.write("SupplierAI est un projet de suivi des achats qui aide à repérer les hausses de prix et à visualiser les économies possibles.")
    st.info("Projet en développement : cette démonstration utilise uniquement des données fictives et ne reçoit pas de données d'entreprise.")

    def ouvrir_demo():
        st.session_state.navigation = "Tableau de bord"

    st.button("Découvrir la démonstration", type="primary", on_click=ouvrir_demo)
    st.write("")
    a, b, c = st.columns(3)
    with a:
        st.subheader("Comparez les prix")
        st.write("Visualisez l'évolution des prix unitaires entre deux comparaisons.")
    with b:
        st.subheader("Repérez les hausses")
        st.write("Identifiez les produits dont les prix ont augmenté chez les fournisseurs fictifs.")
    with c:
        st.subheader("Explorez les données")
        st.write("Filtrez un tableau de bord et découvrez des graphiques interactifs.")
    st.divider()
    st.subheader("Une première étape vers une meilleure visibilité des achats")
    st.write("La version locale du projet permet aussi de saisir des prix et d'importer des fichiers CSV ou Excel. L'accès sécurisé aux données d'entreprise en ligne reste à développer.")
    st.subheader("Vous souhaitez en savoir plus ?")
    st.write("Contactez-nous pour échanger sur le projet et sa démonstration.")
    st.markdown("✉️ [sadisamy44@gmail.com](mailto:sadisamy44@gmail.com)")

elif page == "Tableau de bord":
    st.title("Pilotez vos achats en un coup d’œil")
    st.write("Explorez les variations de prix de fournisseurs fictifs.")
    fournisseur = st.selectbox("Filtrer par fournisseur", ["Tous les fournisseurs"] + sorted(achats["Fournisseur"].unique().tolist()))
    vue = achats if fournisseur == "Tous les fournisseurs" else achats[achats["Fournisseur"] == fournisseur]

    a, b, c, d = st.columns(4)
    a.metric("Fournisseurs", vue["Fournisseur"].nunique())
    b.metric("Produits suivis", len(vue))
    c.metric("Hausses détectées", int((vue["Variation (%)"] > 0).sum()))
    d.metric("Économies détectées", int((vue["Variation (%)"] < 0).sum()))

    st.subheader("Variations par produit")
    graphique = px.bar(vue, x="Variation (%)", y="Produit", color="Statut", orientation="h",
                       hover_data=["Fournisseur"],
                       color_discrete_map={"Hausse": "#d84b55", "Économie": "#168a67", "Stable": "#8b9aac"})
    graphique.update_layout(margin=dict(l=0, r=10, t=10, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(graphique)
    st.subheader("Comparaisons de prix")
    st.caption("Prix unitaires en euros. Les économies indiquent des baisses de prix, sans tenir compte des quantités achetées.")
    st.dataframe(vue, hide_index=True)
    st.info("Tous les fournisseurs, produits et prix sont fictifs. Cette page ne permet pas de saisir ou d’importer des données réelles.")

elif page == "Tester une variation":
    st.title("Testez un calcul")
    st.write("Choisissez deux prix fictifs pour comprendre comment la variation est calculée. Les valeurs ne sont pas enregistrées.")
    a, b = st.columns(2)
    ancien = a.number_input("Ancien prix (€)", min_value=0.0, max_value=1_000_000.0, value=10.0, step=1.0)
    nouveau = b.number_input("Nouveau prix (€)", min_value=0.0, max_value=1_000_000.0, value=12.0, step=1.0)
    if ancien == 0:
        st.info("La variation en pourcentage ne peut pas être calculée lorsque l’ancien prix est nul.")
    else:
        resultat = (nouveau - ancien) / ancien * 100
        st.metric("Variation du prix", f"{resultat:+.2f} %")
        st.write("Formule : (nouveau prix − ancien prix) ÷ ancien prix × 100")
        if resultat > 0:
            st.error("Hausse de prix")
        elif resultat < 0:
            st.success("Baisse de prix")
        else:
            st.info("Prix stable")

else:
    st.title("À propos de SupplierAI")
    st.write("SupplierAI est un projet d’apprentissage pour explorer le suivi des prix fournisseurs avec Python et Streamlit.")
    st.write("Cette version publique est une démonstration en lecture seule. Elle n’a ni compte utilisateur, ni sauvegarde, ni import de fichiers.")
    st.write("La gestion des fournisseurs, des produits et des imports reste disponible dans la version locale du projet.")
