-- Les maisons anciennes sont-elles plus souvent des passoires ?
SELECT
    periode_construction,
    COUNT(*) AS nb_maisons,
    ROUND(AVG(CASE WHEN etiquette_dpe IN ('F', 'G') THEN 100.0 ELSE 0 END), 1) AS pct_passoires
FROM dpe
GROUP BY periode_construction
ORDER BY pct_passoires DESC;
