"""SupplierAI : application locale de suivi des prix fournisseurs."""
import io
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

import database as db
from services import REQUIRED, validate_rows, variation

st.set_page_config(page_title="SupplierAI", page_icon="📊", layout="wide")
db.initialize()

st.markdown("""<style>
    .stApp { color: #152b46; }
    [data-testid="stSidebar"] { background: #10243d; }
    [data-testid="stSidebar"] * { color: #f3f7fc; }
    [data-testid="stMetric"] { background: white; border: 1px solid #e3ebf2;
      padding: 18px; border-radius: 14px; box-shadow: 0 4px 18px #172b4d0a; }
    h1, h2, h3 { color: #102b49; }
    .intro { color:#60748a; margin-top:-0.8rem; margin-bottom:1.6rem; }
    .badge { color:#168a67; font-size:.8rem; font-weight:700; letter-spacing:.08em; }
    [data-testid="stDataFrame"] { border: 1px solid #e3ebf2; border-radius: 10px; }
</style>""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ◈ SupplierAI")
    st.caption("Votre copilote achats")
    page = st.radio("NAVIGATION", ["Vue d’ensemble", "Fournisseurs", "Produits", "Saisir des prix", "Importer un fichier"], label_visibility="collapsed")
    st.divider()
    st.caption("●  Mode local · Données fictives")
    st.caption("Les données restent dans le fichier SQLite de ce projet.")


def header(kicker, title, description):
    st.markdown(f'<div class="badge">{kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<p class="intro">{description}</p>', unsafe_allow_html=True)


def suppliers():
    return db.query("SELECT id, nom FROM fournisseurs ORDER BY nom")


def products():
    return db.query("""SELECT p.id, p.nom, f.nom AS fournisseur, f.id AS fournisseur_id
                       FROM produits p JOIN fournisseurs f ON f.id = p.fournisseur_id
                       ORDER BY f.nom, p.nom""")


def latest_prices():
    rows = db.query("""SELECT f.nom AS fournisseur, p.nom AS produit, x.ancien AS ancien_prix,
                        x.nouveau AS nouveau_prix, x.date_saisie
                        FROM prix x JOIN produits p ON p.id=x.produit_id
                        JOIN fournisseurs f ON f.id=p.fournisseur_id
                        WHERE x.id = (SELECT MAX(y.id) FROM prix y WHERE y.produit_id=p.id)
                        ORDER BY f.nom, p.nom""")
    frame = pd.DataFrame(rows, columns=["fournisseur", "produit", "ancien_prix", "nouveau_prix", "date_saisie"])
    if not frame.empty:
        frame["variation_pct"] = frame.apply(lambda r: variation(r.ancien_prix, r.nouveau_prix), axis=1)
        frame["ecart"] = frame["nouveau_prix"] - frame["ancien_prix"]
        frame["statut"] = frame["ecart"].map(lambda n: "🔴 Hausse" if n > 0 else "🟢 Économie" if n < 0 else "⚪ Stable")
    return frame


if page == "Vue d’ensemble":
    header("VUE D’ENSEMBLE", "Pilotez vos achats en un coup d’œil", "Suivez les dernières variations de prix et identifiez les postes à surveiller.")
    data = latest_prices()
    if data.empty:
        st.info("Ajoutez un produit et une comparaison de prix pour afficher le tableau de bord.")
    else:
        cols = st.columns(4)
        cols[0].metric("Fournisseurs", len(suppliers()))
        cols[1].metric("Produits suivis", len(data))
        cols[2].metric("Hausses détectées", int((data.ecart > 0).sum()), help="Nombre de produits dont le nouveau prix est supérieur à l'ancien.")
        cols[3].metric("Économies détectées", int((data.ecart < 0).sum()), help="Nombre de produits dont le nouveau prix est inférieur à l'ancien.")
        st.write("")
        left, right = st.columns([1.5, 1])
        with left:
            st.subheader("Variations par produit")
            chart_data = data.dropna(subset=["variation_pct"]).copy()
            if chart_data.empty:
                st.info("Les variations ne peuvent pas être calculées lorsque l’ancien prix est nul.")
            else:
                chart_data["libellé"] = chart_data["produit"] + " · " + chart_data["fournisseur"]
                chart_data["sens"] = chart_data["ecart"].map(lambda x: "Hausse" if x > 0 else "Économie" if x < 0 else "Stable")
                fig = px.bar(chart_data, x="variation_pct", y="libellé", color="sens", orientation="h",
                             color_discrete_map={"Hausse": "#d84b55", "Économie": "#168a67", "Stable": "#8b9aac"},
                             labels={"variation_pct": "Variation (%)", "libellé": "", "sens": "Statut"})
                fig.update_layout(height=max(300, len(chart_data)*45), margin=dict(l=0, r=10, t=10, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
        with right:
            st.subheader("Répartition des alertes")
            counts = data["statut"].value_counts().reset_index()
            counts.columns = ["statut", "nombre"]
            fig = px.pie(counts, names="statut", values="nombre", hole=.65,
                         color="statut", color_discrete_map={"🔴 Hausse": "#d84b55", "🟢 Économie": "#168a67", "⚪ Stable": "#8b9aac"})
            fig.update_layout(height=300, margin=dict(l=0,r=0,t=10,b=0), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        st.subheader("Dernières comparaisons")
        st.caption("Une ligne par produit : seule sa dernière comparaison est affichée. Les prix sont unitaires, en euros.")
        display = data.rename(columns={"fournisseur":"Fournisseur", "produit":"Produit", "ancien_prix":"Ancien prix (€)", "nouveau_prix":"Nouveau prix (€)", "variation_pct":"Variation (%)", "statut":"Statut", "date_saisie":"Date"})
        st.dataframe(display[["Fournisseur", "Produit", "Ancien prix (€)", "Nouveau prix (€)", "Variation (%)", "Statut", "Date"]], hide_index=True, use_container_width=True, column_config={"Variation (%)": st.column_config.NumberColumn(format="%.2f %%"), "Ancien prix (€)": st.column_config.NumberColumn(format="%.2f €"), "Nouveau prix (€)": st.column_config.NumberColumn(format="%.2f €")})
        if data.variation_pct.isna().any():
            st.caption("Variation non calculable lorsque l’ancien prix est égal à zéro.")

elif page == "Fournisseurs":
    header("RÉPERTOIRE", "Fournisseurs", "Retrouvez et ajoutez les entreprises que vous souhaitez suivre.")
    with st.form("supplier_form", clear_on_submit=True):
        name = st.text_input("Nom du fournisseur", max_chars=120, placeholder="Ex. Atlas Fournitures")
        submitted = st.form_submit_button("Ajouter le fournisseur", type="primary")
        if submitted:
            try:
                if not name.strip():
                    raise ValueError("Saisissez un nom de fournisseur.")
                db.add_supplier(name.strip())
                st.success("Fournisseur ajouté.")
            except sqlite3.IntegrityError:
                st.error("Ce fournisseur existe déjà.")
            except ValueError as exc:
                st.error(str(exc))
    st.subheader("Votre répertoire")
    entries = suppliers()
    st.dataframe(pd.DataFrame([{"Fournisseur": s["nom"]} for s in entries]), hide_index=True, use_container_width=True)

elif page == "Produits":
    header("CATALOGUE", "Produits", "Organisez les produits par fournisseur pour suivre leurs prix.")
    entries = suppliers()
    if not entries:
        st.info("Ajoutez d’abord un fournisseur dans le menu Fournisseurs.")
    else:
        with st.form("product_form", clear_on_submit=True):
            supplier_id = st.selectbox("Fournisseur", [s["id"] for s in entries], format_func=lambda i: next(s["nom"] for s in entries if s["id"] == i))
            name = st.text_input("Nom du produit", max_chars=120, placeholder="Ex. Papier A4")
            submitted = st.form_submit_button("Ajouter le produit", type="primary")
            if submitted:
                try:
                    if not name.strip():
                        raise ValueError("Saisissez un nom de produit.")
                    db.add_product(name.strip(), supplier_id)
                    st.success("Produit ajouté.")
                except sqlite3.IntegrityError:
                    st.error("Ce produit existe déjà pour ce fournisseur.")
                except ValueError as exc:
                    st.error(str(exc))
        st.subheader("Votre catalogue")
        st.dataframe(pd.DataFrame([{"Produit": p["nom"], "Fournisseur": p["fournisseur"]} for p in products()]), hide_index=True, use_container_width=True)

elif page == "Saisir des prix":
    header("COMPARAISON", "Saisir des prix", "Comparez deux prix unitaires pour un produit de votre catalogue.")
    items = products()
    if not items:
        st.info("Ajoutez d’abord un fournisseur et un produit.")
    else:
        with st.form("price_form", clear_on_submit=True):
            product_id = st.selectbox("Produit et fournisseur", [p["id"] for p in items], format_func=lambda i: next(f'{p["nom"]} · {p["fournisseur"]}' for p in items if p["id"] == i))
            c1, c2 = st.columns(2)
            ancien = c1.number_input("Ancien prix unitaire (€)", min_value=0.0, max_value=1_000_000_000.0, step=0.01, format="%.2f")
            nouveau = c2.number_input("Nouveau prix unitaire (€)", min_value=0.0, max_value=1_000_000_000.0, step=0.01, format="%.2f")
            submitted = st.form_submit_button("Enregistrer la comparaison", type="primary")
            if submitted:
                item = next(p for p in items if p["id"] == product_id)
                db.save_records(validate_rows(pd.DataFrame([[item["fournisseur"], item["nom"], ancien, nouveau]], columns=REQUIRED)))
                pct = variation(ancien, nouveau)
                result = "variation non calculable car l’ancien prix est nul" if pct is None else f"variation : {pct:+.2f} %"
                (st.error if nouveau > ancien else st.success if nouveau < ancien else st.info)(f"Comparaison enregistrée : {result}.")

else:
    header("DONNÉES", "Importer un fichier", "Ajoutez plusieurs comparaisons à partir d’un fichier CSV ou Excel.")
    st.info("Colonnes obligatoires : fournisseur, produit, ancien_prix, nouveau_prix. Un fichier importé ajoute une nouvelle comparaison pour chaque ligne.")
    example = pd.DataFrame([["Atlas Fournitures", "Papier A4", 24, 27.6], ["Nova Industrie", "Gants de protection", 18.5, 17]], columns=REQUIRED)
    st.download_button("Télécharger un modèle CSV fictif", example.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"), "modele_supplierai.csv", "text/csv")
    file = st.file_uploader("Choisissez un fichier CSV ou Excel (.xlsx)", type=["csv", "xlsx"], help="10 Mo maximum, 5 000 lignes maximum. Pour les CSV, séparateur virgule ou point-virgule et encodage UTF-8.")
    if file:
        try:
            if file.size > 10 * 1024 * 1024:
                raise ValueError("Le fichier dépasse la limite de 10 Mo.")
            if file.name.lower().endswith(".csv"):
                raw = file.getvalue().decode("utf-8-sig")
                frame = pd.read_csv(io.StringIO(raw), sep=None, engine="python", dtype=str, nrows=5001)
            else:
                frame = pd.read_excel(file, dtype=str, nrows=5001, engine="openpyxl")
            records = validate_rows(frame)
            st.success(f"{len(records)} ligne(s) valide(s), prêtes à être importées.")
            st.dataframe(pd.DataFrame(records, columns=REQUIRED).head(20), hide_index=True, use_container_width=True)
            if st.button("Importer les comparaisons", type="primary"):
                db.save_records(records)
                st.success(f"Import terminé : {len(records)} comparaison(s) enregistrée(s).")
                st.caption("Pour éviter un doublon, ne cliquez pas à nouveau sur le bouton pour ce fichier.")
        except (ValueError, UnicodeDecodeError, pd.errors.ParserError, ImportError) as exc:
            st.error(f"Import impossible : {exc}")
        except Exception:
            st.error("Impossible de lire ce fichier. Vérifiez qu’il s’agit d’un CSV UTF-8 ou d’un fichier Excel .xlsx valide.")
