"""Calculs et validation, indépendants de l'interface graphique."""
import math
import pandas as pd

REQUIRED = ["fournisseur", "produit", "ancien_prix", "nouveau_prix"]


def variation(ancien, nouveau):
    """Retourne une variation en %, ou None si l'ancien prix est nul."""
    return None if ancien == 0 else (nouveau - ancien) / ancien * 100


def validate_rows(frame):
    """Vérifie tout le fichier avant de permettre un import atomique."""
    frame = frame.copy()
    frame.columns = [str(c).strip().lower() for c in frame.columns]
    if frame.columns.duplicated().any():
        raise ValueError("Le fichier contient des noms de colonnes en double.")
    missing = [c for c in REQUIRED if c not in frame.columns]
    if missing:
        raise ValueError("Colonnes manquantes : " + ", ".join(missing))
    if frame.empty:
        raise ValueError("Le fichier ne contient aucune ligne.")
    if len(frame) > 5000:
        raise ValueError("Le fichier ne doit pas dépasser 5 000 lignes.")
    records = []
    for pos, row in enumerate(frame.to_dict("records"), start=2):
        names = []
        for key in ("fournisseur", "produit"):
            value = row[key]
            if pd.isna(value) or not str(value).strip() or len(str(value).strip()) > 120:
                raise ValueError(f"Ligne {pos} : {key} doit contenir entre 1 et 120 caractères.")
            names.append(str(value).strip())
        prices = []
        for key in ("ancien_prix", "nouveau_prix"):
            try:
                number = float(str(row[key]).strip().replace(",", "."))
            except (TypeError, ValueError):
                raise ValueError(f"Ligne {pos} : {key} doit être un nombre positif ou nul.") from None
            if not math.isfinite(number) or number < 0 or number > 1_000_000_000:
                raise ValueError(f"Ligne {pos} : {key} doit être compris entre 0 et 1 milliard.")
            prices.append(number)
        records.append((*names, *prices))
    return records
