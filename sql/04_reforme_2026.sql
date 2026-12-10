-- La réforme de 2026 change-t-elle les classes des maisons électriques ?
SELECT
    type_energie_principale_chauffage AS chauffage,
    CASE WHEN date_etablissement_dpe < '2026-01-01' THEN 'avant 2026' ELSE '2026' END AS periode,
    COUNT(*) AS nb_maisons,
    ROUND(AVG(CASE WHEN etiquette_dpe IN ('F', 'G') THEN 100.0 ELSE 0 END), 1) AS pct_passoires
FROM dpe
WHERE type_energie_principale_chauffage IN ('Électricité', 'Gaz naturel')
GROUP BY chauffage, periode
ORDER BY chauffage, periode DESC;
