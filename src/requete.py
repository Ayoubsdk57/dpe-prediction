"""Exécute un fichier SQL et affiche le résultat.

Exemple : python src/requete.py sql/01_classes.sql
"""

import sqlite3
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent.parent / "data" / "processed" / "dpe.db"

requete = Path(sys.argv[1]).read_text(encoding="utf-8")
connexion = sqlite3.connect(BASE)
print(pd.read_sql(requete, connexion).to_string(index=False))
connexion.close()
