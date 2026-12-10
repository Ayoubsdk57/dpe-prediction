-- Combien de maisons dans chaque classe ?
SELECT
    etiquette_dpe,
    COUNT(*) AS nb_maisons,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM dpe), 1) AS pourcentage
FROM dpe
GROUP BY etiquette_dpe
ORDER BY etiquette_dpe;
