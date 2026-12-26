# Découvrir SupplierAI pas à pas

Ce guide est un point de départ pour apprendre Python en lisant une application. Il accompagne la version du dossier `SupplierAI` : elle compare deux prix unitaires par produit et fonctionne sur votre ordinateur.

## 1. Comment circule l'information ?

Imaginez que vous ajoutez une comparaison pour du papier :

1. Vous saisissez l'ancien prix et le nouveau prix dans une page affichée par **Streamlit** (`app.py`).
2. `services.py` vérifie les valeurs et calcule le pourcentage de variation.
3. `database.py` enregistre la comparaison dans le fichier local `supplierai.db` grâce à **SQLite**.
4. Au prochain affichage, l'application lit les données enregistrées. **Pandas** les organise et **Plotly** crée les graphiques.

Le programme redessine les pages lorsque vous utilisez un contrôle. Streamlit s'occupe de ce fonctionnement : vous n'avez pas besoin de créer vous-même une page HTML complète.

## 2. Commencer par une fonction courte : `variation`

Ouvrez `services.py` et cherchez `def variation(ancien, nouveau):`.

```python
def variation(ancien, nouveau):
    return None if ancien == 0 else (nouveau - ancien) / ancien * 100
```

- `def` crée une **fonction**, c'est-à-dire une petite action à laquelle on donne un nom.
- `ancien` et `nouveau` sont ses **paramètres** : les valeurs qu'elle reçoit.
- `return` renvoie le résultat à la partie du programme qui a appelé la fonction.
- Si l'ancien prix vaut zéro, elle renvoie `None` : on ne peut pas diviser par zéro.
- Sinon, elle calcule `(nouveau - ancien) / ancien × 100`.

Par exemple, pour un prix passant de 10 € à 12 €, le résultat est `(12 - 10) / 10 × 100`, soit **20 %**. De 10 € à 9 €, le résultat est **−10 %**.

**À essayer :** prenez une feuille et calculez le résultat pour un prix qui passe de 20 € à 25 €. Vérifiez ensuite dans l'application avec des données fictives.

## 3. Comprendre les contrôles d'import

Toujours dans `services.py`, lisez `validate_rows(frame)`. `frame` est un tableau Pandas. La fonction vérifie notamment les noms des colonnes, les noms de fournisseurs et de produits et les prix. Elle refuse les valeurs négatives, les nombres non valides et les fichiers trop longs. Elle renvoie une liste de lignes si tout est correct.

`if` signifie « si », et `raise ValueError(...)` arrête la validation avec un message d'erreur. Une boucle `for` permet de répéter les mêmes vérifications pour chaque ligne.

## 4. Comprendre la sauvegarde avec SQLite

Ouvrez `database.py` :

- `initialize()` crée les tables si elles n'existent pas et ajoute des exemples fictifs au premier démarrage.
- `fournisseurs`, `produits` et `prix` sont trois tables de la base : elles ressemblent à des feuilles de tableau liées entre elles.
- `save_records()` enregistre des comparaisons ; `query()` lit les informations demandées.
- Les `?` dans les requêtes SQL servent à transmettre les valeurs séparément du texte de la requête. Cela évite de construire une requête en collant directement une saisie utilisateur.
- Une **transaction** regroupe les écritures : en cas d'erreur, les changements de l'opération sont annulés.

Le fichier `supplierai.db` contient les données de l'application. Il est exclu de Git par `.gitignore`.

## 5. Lire l'interface

Dans `app.py`, commencez par le haut :

1. Les lignes `import ...` rendent disponibles Streamlit, Pandas et Plotly.
2. `st.set_page_config(...)` configure la page.
3. `with st.sidebar:` définit le menu latéral ; `st.radio(...)` permet de choisir une rubrique.
4. Les blocs `if page == ...` et `elif page == ...` affichent la rubrique sélectionnée.
5. `st.form`, `st.text_input` et `st.number_input` créent les formulaires. `st.dataframe` affiche les tableaux et `st.plotly_chart` les graphiques.

Dans la vue d'ensemble, seule la dernière comparaison enregistrée pour chaque produit est utilisée. Les cartes indiquent le nombre de hausses et de baisses : elles ne calculent pas une économie totale, car aucune quantité achetée n'est saisie.

## 6. À quoi servent les autres fichiers ?

- `requirements.txt` : les bibliothèques à installer.
- `.streamlit/config.toml` : couleurs et configuration du serveur local.
- `.gitignore` : fichiers à ne pas enregistrer dans Git, comme la base et l'environnement virtuel.
- `tests/test_supplierai.py` : exemples de vérifications automatiques des calculs et de la base.
- `README.md` : instructions d'installation et d'utilisation.

## 7. Votre première modification

Dans `app.py`, cherchez le texte `Votre copilote achats`. Remplacez-le par un texte de votre choix, en laissant les guillemets autour. Enregistrez le fichier puis regardez le menu latéral dans votre navigateur. Vous venez de modifier une chaîne de caractères et de voir son effet dans l'application !

Ensuite, essayez de modifier un libellé de carte. Faites une petite modification à la fois ; si un message d'erreur apparaît, vérifiez les guillemets et l'indentation (les espaces en début de ligne).

## 8. Git et GitHub, en deux mots

**Git** suit les versions de vos fichiers sur votre ordinateur. Un *commit* est un point de sauvegarde avec un message. **GitHub** héberge une copie du dépôt en ligne ; un dépôt public peut être lu par tout le monde. Avant chaque envoi, vérifiez la liste des fichiers : ne partagez ni données réelles, ni mots de passe, ni clés privées.
