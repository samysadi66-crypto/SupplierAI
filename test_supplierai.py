import io
import sqlite3
import tempfile
import unittest
from pathlib import Path

import pandas as pd

import database as db
from services import REQUIRED, validate_rows, variation


class CalculsEtImports(unittest.TestCase):
    def test_variations(self):
        self.assertAlmostEqual(variation(100, 115), 15)
        self.assertAlmostEqual(variation(100, 80), -20)
        self.assertEqual(variation(10, 10), 0)
        self.assertIsNone(variation(0, 5))

    def test_validation(self):
        frame = pd.DataFrame([[" Atlas ", " Papier ", "10,5", "12"]], columns=REQUIRED)
        self.assertEqual(validate_rows(frame), [("Atlas", "Papier", 10.5, 12.0)])
        for value in ("-1", "inf", "abc", ""):
            bad = pd.DataFrame([["Atlas", "Papier", value, "12"]], columns=REQUIRED)
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_rows(bad)
        with self.assertRaises(ValueError):
            validate_rows(pd.DataFrame({"produit": ["Papier"]}))
        with self.assertRaises(ValueError):
            validate_rows(pd.DataFrame([["", "Papier", 10, 12]], columns=REQUIRED))


class BaseDeDonnees(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "test.db"
        db.initialize(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_initialisation_et_ajout(self):
        db.initialize(self.path)
        self.assertEqual(db.query("SELECT COUNT(*) AS n FROM prix", path=self.path)[0]["n"], 6)
        db.save_records([("Fournisseur test", "Article test", 10, 12)], self.path)
        row = db.query("SELECT ancien, nouveau FROM prix ORDER BY id DESC LIMIT 1", path=self.path)[0]
        self.assertEqual((row["ancien"], row["nouveau"]), (10, 12))
        db.add_supplier("Autre fournisseur", self.path)
        supplier = db.query("SELECT id FROM fournisseurs WHERE nom=?", ("Autre fournisseur",), self.path)[0]
        db.add_product("Autre produit", supplier["id"], self.path)
        self.assertEqual(len(db.query("SELECT * FROM produits WHERE nom=?", ("Autre produit",), self.path)), 1)

    def test_import_annule_en_cas_erreur(self):
        with self.assertRaises(sqlite3.IntegrityError):
            db.save_records([("Test", "Article", 10, 11), ("Test", "Autre", -1, 2)], self.path)
        self.assertEqual(len(db.query("SELECT * FROM fournisseurs WHERE nom=?", ("Test",), self.path)), 0)

    def test_import_csv_et_excel(self):
        exemple = pd.DataFrame([["Acme fictif", "Papier test", "10,5", "12"]], columns=REQUIRED)
        csv = exemple.to_csv(index=False, sep=";")
        excel = io.BytesIO()
        exemple.to_excel(excel, index=False)
        excel.seek(0)
        frames = [pd.read_csv(io.StringIO(csv), sep=None, engine="python", dtype=str),
                  pd.read_excel(excel, engine="openpyxl", dtype=str)]
        for frame in frames:
            db.save_records(validate_rows(frame), self.path)
        rows = db.query("SELECT ancien, nouveau FROM prix ORDER BY id DESC LIMIT 2", path=self.path)
        self.assertEqual([(r["ancien"], r["nouveau"]) for r in rows], [(10.5, 12.0), (10.5, 12.0)])


if __name__ == "__main__":
    unittest.main()
