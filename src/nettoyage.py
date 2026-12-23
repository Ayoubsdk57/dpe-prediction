"""Étape 4 : nettoie les DPE bruts et écrit un fichier propre."""

from pathlib import Path

import pandas as pd

PROJET = Path(__file__).parent.parent
BRUT = PROJET / "data" / "raw" / "dpe_maisons_95.csv"
PROPRE = PROJET / "data" / "processed" / "maisons_propres.csv"


def journal(avant, apres, raison):
    """Affiche combien de lignes une décision a retirées."""
    print(f"{raison} : {len(avant) - len(apres)} lignes retirées, {len(apres)} restantes")


def regrouper(colonne, regles):
    """Classe chaque texte dans un groupe selon des mots-clés. La dernière règle vraie gagne."""
    resultat = pd.Series("Autre", index=colonne.index)
    for motif, groupe in regles:
        masque = colonne.str.contains(motif, case=False)
        resultat[masque] = groupe
    return resultat


if __name__ == "__main__":
    df = pd.read_csv(BRUT, dtype={"version_dpe": str}, low_memory=False)
    print(f"Départ : {len(df)} lignes")

    # Décision 1 : surface entre 20 et 400 m²
    # Raison : au-delà, erreurs de saisie probables (0,15 % des lignes)
    avant = df
    df = df[df["surface_habitable_logement"].between(20, 400)]
    journal(avant, df, "Surface hors 20-400 m²")

    # Décision 2 : hauteur sous plafond hors 1,8-6 m → case vidée
    # Raison : valeurs impossibles (0,4 m, 277 m), mais le reste de la ligne est fiable
    hauteur = df["hauteur_sous_plafond"]
    hauteur_fausse = (hauteur < 1.8) | (hauteur > 6)
    print(f"Hauteur hors 1,8-6 m : {hauteur_fausse.sum()} cases vidées")
    df.loc[hauteur_fausse, "hauteur_sous_plafond"] = None


    # Décision 3 : suppression de la colonne annee_construction
    # Raison : vide à 53 %, parfois fausse (1200), redondante avec periode_construction

    df = df.drop(columns=["annee_construction"])


    # Décision 4 : suppression des colonnes inutiles
    # Raison : colonnes inutiles pour l'analyse
    df=df.drop(columns=["type_installation_chauffage","classe_altitude","numero_dpe_remplace","presence_production_pv"])


    # Décision 5: une seule colonne pour l'isolation du toit
    # Raison : une maison n'a en général qu'un type de toit ; si plusieurs, on garde le pire niveau
    colonnes_toit = [
        "qualite_isolation_plancher_haut_comble_perdu",
        "qualite_isolation_plancher_haut_comble_amenage",
        "qualite_isolation_plancher_haut_toit_terrasse",
    ]

    df["isolation_toit"] = "inconnu"

    for niveau in ["très bonne", "bonne", "moyenne", "insuffisante"]:
        masque = (df[colonnes_toit] == niveau).any(axis=1)
        df.loc[masque, "isolation_toit"] = niveau

    df = df.drop(columns=colonnes_toit)
    print(df["isolation_toit"].value_counts())


    # Décision 6 : cases vides restantes
    # Raison : texte → "inconnu" pour ne pas perdre des milliers de lignes
    colonnes_inconnu = [
        "type_ventilation",
        "type_generateur_n1_ecs_n1",
        "type_generateur_n1_installation_n1",
        "qualite_isolation_plancher_bas",
    ]
    df[colonnes_inconnu] = df[colonnes_inconnu].fillna("inconnu")

    # Raison : une seule case vide par colonne, perte négligeable
    avant = df
    df = df.dropna(subset=["qualite_isolation_murs", "nombre_niveau_logement"])
    journal(avant, df, "Murs ou niveaux non renseignés")


    vides = df.isna().sum()
    print(vides[vides > 0])


    # Décision 7 : regroupement des énergies rares
    # Raison : trop peu d'exemples pour apprendre (2 maisons au butane) ; regroupées par ressemblance
    regroupement = {
        "GPL": "Gaz en citerne ou bouteille",
        "Propane": "Gaz en citerne ou bouteille",
        "Butane": "Gaz en citerne ou bouteille",
        "Bois – Bûches": "Bois",
        "Bois – Granulés (pellets) ou briquettes": "Bois",
        "Bois – Plaquettes d’industrie": "Bois",
        "Bois – Plaquettes forestières": "Bois",
        "Fioul domestique": "Fioul ou charbon",
        "Charbon": "Fioul ou charbon",
        "Électricité d'origine renouvelable utilisée dans le bâtiment": "Électricité",
        "Non affecté": "inconnu",
    }

    colonnes_energie = ["type_energie_principale_chauffage", "type_energie_principale_ecs"]
    df[colonnes_energie] = df[colonnes_energie].replace(regroupement)

    for colonne in colonnes_energie:

        print(df[colonne].value_counts())

    # Décision 8 : générateurs et ventilation regroupés par technologie
    # Raison : 125, 97 et 39 valeurs mélangeant énergie, technologie et date ;
    # l'énergie est déjà dans une autre colonne. Règles du général au précis.
    regles_chauffage = [
        ("chaudière", "Chaudière standard ou classique"),
        ("chaudière.*basse température", "Chaudière basse température"),
        ("chaudière.*condensation", "Chaudière à condensation"),
        ("électrique|effet joule", "Électrique direct"),
        ("bois|bûche|granulés|insert|foyer|cuisinière", "Appareil à bois"),
        ("réseau de chaleur", "Réseau de chaleur"),
        ("PAC|pompe à chaleur", "Pompe à chaleur"),
        ("^inconnu$", "inconnu"),
    ]
    regles_eau_chaude = [
        ("chaudière|autre système à combustion", "Chaudière standard ou classique"),
        ("chaudière.*basse température", "Chaudière basse température"),
        ("chaudière.*condensation", "Chaudière à condensation"),
        ("accumulateur|chauffe-eau gaz|chauffe-eau gpl", "Chauffe-eau gaz"),
        ("électrique", "Électrique direct"),
        ("bois|bûche|granulés", "Appareil à bois"),
        ("réseau de chaleur", "Réseau de chaleur"),
        ("CET|PAC|pompe à chaleur", "Pompe à chaleur"),  # CET : chauffe-eau thermodynamique
        ("^inconnu$", "inconnu"),
    ]
    regles_ventilation = [
        ("fenêtres", "Ouverture des fenêtres"),
        ("naturelle|entrées d'air hautes", "Ventilation naturelle"),
        ("VMC", "VMC simple flux autoréglable"),
        ("VMC.*hygro", "VMC simple flux hygroréglable"),
        ("VMC DF|puits climatique", "VMC double flux"),
        ("conduit existant|hybride", "Mécanique sur conduit ou hybride"),
        ("^inconnu$|^non affecté$", "inconnu"),
    ]
    regles = {
        "type_generateur_n1_installation_n1": regles_chauffage,
        "type_generateur_n1_ecs_n1": regles_eau_chaude,
        "type_ventilation": regles_ventilation,
    }
    for colonne, regles_colonne in regles.items():
        df[colonne] = regrouper(df[colonne], regles_colonne)
        print(df[colonne].value_counts())

    # Décision 9 : retrait des DPE dont la classe contredit leurs propres chiffres
    # Raison : classe = la pire des deux notes (consommation, émissions). Toutes les années sont
    # gardées, car l'ADEME a recalculé les anciens DPE avec le coefficient électrique de 2026 (1,9).
    # Les colonnes interdites servent ici à CONTRÔLER la cible, jamais à la prédire.
    infini = float("inf")
    seuils_conso = [-infini, 70, 110, 180, 250, 330, 420, infini]  # kWh/m²/an
    seuils_ges = [-infini, 6, 11, 30, 50, 70, 100, infini]  # kg CO2/m²/an

    note_conso = pd.cut(df["conso_5_usages_par_m2_ep"], seuils_conso, right=False, labels=False)
    note_ges = pd.cut(df["emission_ges_5_usages_par_m2"], seuils_ges, right=False, labels=False)
    note_calculee = pd.concat([note_conso, note_ges], axis=1).max(axis=1)
    note_affichee = df["etiquette_dpe"].map({"A": 0, "B": 1, "C": 2, "D": 3, "E": 4, "F": 5, "G": 6})

    # Sous 40 m², d'autres seuils s'appliquent : on ne contrôle pas ces maisons
    incoherent = (
        (df["surface_habitable_logement"] >= 40)
        & note_calculee.notna()
        & (note_calculee != note_affichee)
    )
    avant = df
    df = df[~incoherent]
    journal(avant, df, "Classe contraire aux chiffres du DPE")

    # Contrôle final et enregistrement : toujours en dernier
    print(f"Fin : {len(df)} lignes, {df.shape[1]} colonnes")
    print(df["etiquette_dpe"].value_counts(normalize=True).sort_index())
    df.to_csv(PROPRE, index=False)
