"""Étape 3 : charge le fichier CSV dans une base SQLite."""

import sqlite3
from pathlib import Path

import pandas as pd

PROJET = Path(__file__).parent.parent
CSV = PROJET / "data" / "raw" / "dpe_maisons_95.csv"
BASE = PROJET / "data" / "processed" / "dpe.db"
SCHEMA = PROJET / "sql" / "schema.sql"

if __name__ == "__main__":
    # 1. Lire le CSV (version_dpe est un nom de version, pas un nombre)
    maisons = pd.read_csv(CSV, dtype={"version_dpe": str}, low_memory=False)

    # 2. Ouvrir la base (le fichier est créé s'il n'existe pas)
    connexion = sqlite3.connect(BASE)

    # 3. Créer la table vide
    connexion.executescript(SCHEMA.read_text(encoding="utf-8"))

    # 4. Insérer les maisons dans la table
    maisons.to_sql("dpe", connexion, if_exists="append", index=False)

    # 5. Contrôler que tout est arrivé
    nb = connexion.execute("SELECT COUNT(*) FROM dpe").fetchone()[0]
    connexion.close()
    if nb != len(maisons):
        raise ValueError(f"Incomplet : {nb} lignes sur {len(maisons)}")
    print(f"{nb} maisons dans la base")
