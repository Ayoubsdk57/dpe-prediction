"""Étape 2 : télécharge les DPE des maisons du Val-d'Oise depuis l'API de l'ADEME."""

import time
from pathlib import Path

import pandas as pd
import requests

# --- 1. Les réglages ---
URL = "https://data.ademe.fr/data-fair/api/v1/datasets/dpe03existant/lines"
FILTRE = "code_departement_ban:95 AND type_batiment:maison"
FICHIER = Path(__file__).parent.parent / "data" / "raw" / "dpe_maisons_95.csv"

COLONNES = [
    # Identifier le DPE et la maison
    "numero_dpe", "numero_dpe_remplace", "identifiant_ban",
    "date_etablissement_dpe", "version_dpe",
    # Ce qu'on veut prédire
    "etiquette_dpe",
    # Les caractéristiques de la maison
    "surface_habitable_logement", "hauteur_sous_plafond", "nombre_niveau_logement",
    "annee_construction", "periode_construction", "classe_altitude",
    "type_energie_principale_chauffage", "type_installation_chauffage",
    "type_generateur_n1_installation_n1",
    "type_energie_principale_ecs", "type_generateur_n1_ecs_n1",
    "type_ventilation", "presence_production_pv",
    "qualite_isolation_murs", "qualite_isolation_menuiseries",
    "qualite_isolation_plancher_bas",
    "qualite_isolation_plancher_haut_comble_perdu",
    "qualite_isolation_plancher_haut_comble_amenage",
    "qualite_isolation_plancher_haut_toit_terrasse",
    # ATTENTION, fuite de données : pour contrôler, JAMAIS pour prédire
    "conso_5_usages_par_m2_ep", "emission_ges_5_usages_par_m2",
]


#  2. Télécharger toutes les pages 
def telecharger():
    lignes = []
    total = None
    url = URL
    params = {"qs": FILTRE, "select": ",".join(COLONNES), "size": 5000}

    while url:
        reponse = requests.get(url, params=params, timeout=120)
        reponse.raise_for_status()  # arrête tout si l'API renvoie une erreur
        page = reponse.json()

        if total is None:
            total = page["total"]  # l'API ne le donne qu'à la première page
        if not page["results"]:
            break
        lignes.extend(page["results"])
        print(f"{len(lignes)} / {total} maisons")

        url = page.get("next")  # l'adresse de la page suivante
        params = None           # elle contient déjà les paramètres
        time.sleep(1)           # on ménage le serveur de l'ADEME

    # --- 3. Vérifier qu'il ne manque rien ---
    if len(lignes) != total:
        raise ValueError(f"Incomplet : {len(lignes)} lignes sur {total}")
    return pd.DataFrame(lignes, columns=COLONNES)


# --- 4. Lancer et enregistrer ---
if __name__ == "__main__":
    maisons = telecharger()
    maisons.to_csv(FICHIER, index=False)
    print(f"Enregistré : {FICHIER}")
