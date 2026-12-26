"""Stockage local : requêtes paramétrées et transactions SQLite."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).parent / "supplierai.db"


@contextmanager
def connection(path=DB_PATH):
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize(path=DB_PATH):
    with connection(path) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS fournisseurs (
            id INTEGER PRIMARY KEY, nom TEXT NOT NULL UNIQUE COLLATE NOCASE);
        CREATE TABLE IF NOT EXISTS produits (
            id INTEGER PRIMARY KEY, nom TEXT NOT NULL, fournisseur_id INTEGER NOT NULL,
            FOREIGN KEY(fournisseur_id) REFERENCES fournisseurs(id),
            UNIQUE(nom, fournisseur_id));
        CREATE TABLE IF NOT EXISTS prix (
            id INTEGER PRIMARY KEY, produit_id INTEGER NOT NULL,
            ancien REAL NOT NULL CHECK(ancien >= 0), nouveau REAL NOT NULL CHECK(nouveau >= 0),
            date_saisie TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY(produit_id) REFERENCES produits(id));
        """)
        # L'initialisation est effectuée une seule fois, même si les tables sont vides.
        db.execute("CREATE TABLE IF NOT EXISTS metadata (cle TEXT PRIMARY KEY, valeur TEXT)")
        if not db.execute("SELECT 1 FROM metadata WHERE cle = 'initialise'").fetchone():
            add_records(db, [
                ("Atlas Fournitures", "Papier A4", 24.0, 27.6),
                ("Atlas Fournitures", "Cartouches d'encre", 85.0, 80.0),
                ("Nova Industrie", "Gants de protection", 18.5, 21.0),
                ("Nova Industrie", "Lunettes de sécurité", 12.0, 10.8),
                ("Éco Emballages", "Cartons recyclés", 32.0, 36.0),
                ("Éco Emballages", "Ruban adhésif", 8.0, 8.0),
            ])
            db.execute("INSERT INTO metadata VALUES ('initialise', 'oui')")


def add_records(db, records):
    for fournisseur, produit, ancien, nouveau in records:
        db.execute("INSERT OR IGNORE INTO fournisseurs(nom) VALUES (?)", (fournisseur,))
        supplier_id = db.execute("SELECT id FROM fournisseurs WHERE nom = ? COLLATE NOCASE", (fournisseur,)).fetchone()[0]
        db.execute("INSERT OR IGNORE INTO produits(nom, fournisseur_id) VALUES (?, ?)", (produit, supplier_id))
        product_id = db.execute("SELECT id FROM produits WHERE nom = ? AND fournisseur_id = ?", (produit, supplier_id)).fetchone()[0]
        db.execute("INSERT INTO prix(produit_id, ancien, nouveau) VALUES (?, ?, ?)", (product_id, ancien, nouveau))


def save_records(records, path=DB_PATH):
    with connection(path) as db:
        add_records(db, records)


def add_supplier(name, path=DB_PATH):
    with connection(path) as db:
        db.execute("INSERT INTO fournisseurs(nom) VALUES (?)", (name,))


def add_product(name, supplier_id, path=DB_PATH):
    with connection(path) as db:
        db.execute("INSERT INTO produits(nom, fournisseur_id) VALUES (?, ?)", (name, supplier_id))


def query(sql, params=(), path=DB_PATH):
    with connection(path) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(sql, params).fetchall()]
