-- Quel chauffage a la plus grande part de passoires (classes F et G) ?
SELECT
    type_energie_principale_chauffage AS chauffage,
    COUNT(*) AS nb_maisons,
    ROUND(AVG(CASE WHEN etiquette_dpe IN ('F', 'G') THEN 100.0 ELSE 0 END), 1) AS pct_passoires
FROM dpe
GROUP BY chauffage
HAVING COUNT(*) >= 100
ORDER BY pct_passoires DESC;
