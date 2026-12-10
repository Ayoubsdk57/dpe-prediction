-- Structure de la table : une ligne = un DPE
DROP TABLE IF EXISTS dpe;

CREATE TABLE dpe (
    -- Identifier le DPE et la maison
    numero_dpe                                    TEXT PRIMARY KEY,
    numero_dpe_remplace                           TEXT,
    identifiant_ban                               TEXT,
    date_etablissement_dpe                        TEXT NOT NULL,
    version_dpe                                   TEXT,
    -- Ce qu'on veut prédire
    etiquette_dpe                                 TEXT NOT NULL
        CHECK (etiquette_dpe IN ('A', 'B', 'C', 'D', 'E', 'F', 'G')),
    -- Les caractéristiques de la maison
    surface_habitable_logement                    REAL,
    hauteur_sous_plafond                          REAL,
    nombre_niveau_logement                        REAL,
    annee_construction                            INTEGER,
    periode_construction                          TEXT,
    classe_altitude                               TEXT,
    type_energie_principale_chauffage             TEXT,
    type_installation_chauffage                   TEXT,
    type_generateur_n1_installation_n1            TEXT,
    type_energie_principale_ecs                   TEXT,
    type_generateur_n1_ecs_n1                     TEXT,
    type_ventilation                              TEXT,
    presence_production_pv                        TEXT,
    qualite_isolation_murs                        TEXT,
    qualite_isolation_menuiseries                 TEXT,
    qualite_isolation_plancher_bas                TEXT,
    qualite_isolation_plancher_haut_comble_perdu   TEXT,
    qualite_isolation_plancher_haut_comble_amenage TEXT,
    qualite_isolation_plancher_haut_toit_terrasse  TEXT,
    -- ATTENTION, fuite de données : pour contrôler, JAMAIS pour prédire
    conso_5_usages_par_m2_ep                      REAL,
    emission_ges_5_usages_par_m2                  REAL
);
