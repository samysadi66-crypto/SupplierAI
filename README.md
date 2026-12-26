# SupplierAI — première version locale

SupplierAI aide à comparer les prix unitaires de produits achetés auprès de fournisseurs. Les données fournies au premier démarrage sont **entièrement fictives**. Cette version est gratuite et fonctionne sur votre ordinateur : elle ne crée aucun compte et ne publie rien sur Internet.

## 1. Comprendre les fichiers

- `app.py` construit les pages et les graphiques avec Streamlit et Plotly.
- `database.py` crée et interroge la base locale SQLite avec des requêtes paramétrées.
- `services.py` vérifie les données et calcule les variations.
- `requirements.txt` liste les bibliothèques à installer.
- `tests/` contient les tests automatiques.
- `.venv/` contient un environnement Python séparé pour le projet.
- `supplierai.db` est créé automatiquement au premier démarrage et contient les données de l'application.

## 2. Démarrer l'application sous Windows

Dans un terminal PowerShell, placez-vous dans le dossier `SupplierAI` puis exécutez :

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Ouvrez ensuite **http://localhost:8501** dans votre navigateur. Pour arrêter le serveur, revenez dans le terminal et appuyez sur **Ctrl+C**. Le serveur écoute uniquement sur l'ordinateur local.

Si vous recréez le projet sur un autre ordinateur, installez Python, créez un environnement virtuel avec `py -m venv .venv`, puis installez les bibliothèques avec `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.

Pour une lecture progressive du code, consultez [APPRENDRE.md](APPRENDRE.md).

## 3. Utiliser l'application

1. Consultez la **Vue d’ensemble** : les cartes comptent les fournisseurs, produits suivis, hausses et économies. Les graphiques sont interactifs.
2. Dans **Fournisseurs**, ajoutez un nom fictif.
3. Dans **Produits**, choisissez un fournisseur et ajoutez un produit fictif.
4. Dans **Saisir des prix**, choisissez le produit, puis indiquez ses anciens et nouveaux prix unitaires en euros.
5. Dans **Importer un fichier**, téléchargez le modèle fictif, remplissez-le et importez un CSV UTF-8 ou Excel `.xlsx`. Les colonnes requises sont `fournisseur`, `produit`, `ancien_prix`, `nouveau_prix`. Les fournisseurs et produits manquants sont créés automatiquement. Un clic sur le bouton ajoute les comparaisons ; un nouvel import du même fichier les ajoutera une seconde fois.

Le tableau de bord affiche uniquement la dernière comparaison enregistrée pour chaque produit. La variation est `(nouveau prix - ancien prix) / ancien prix × 100` ; si l'ancien prix vaut zéro, elle est indiquée comme non calculable. Les économies sont des baisses de prix unitaires, pas des économies totales : aucune quantité d'achat n'est prise en compte.

## 4. Tester

Dans le dossier du projet :

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Les tests vérifient les hausses, baisses, prix nuls, contrôles d'import et transactions SQLite sur une base temporaire.

## 5. Sécurité et limites de cette première version

- L'application écoute sur `127.0.0.1`, les statistiques d'utilisation Streamlit sont désactivées et les données restent dans `supplierai.db`. Gardez ce fichier privé et faites-en une copie pour sauvegarder vos données.
- Les saisies sont contrôlées, les requêtes SQL sont paramétrées et les imports sont limités à 10 Mo et 5 000 lignes. Importez uniquement des fichiers de confiance.
- Il n'y a pas d'authentification, de gestion des rôles ni de chiffrement. Cette version est une démonstration locale, pas encore un SaaS multiutilisateur. Avant toute mise en ligne ou utilisation de données réelles, il faudra notamment ajouter une authentification, isoler les données de chaque entreprise et revoir la sécurité et les sauvegardes.
- Les fichiers CSV et Excel servent à charger des données locales ; aucun service de traitement de fichiers externe n'est utilisé.
