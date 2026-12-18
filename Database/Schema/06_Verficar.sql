SELECT category, COUNT(*)
FROM critical_infrastructure
GROUP BY category
ORDER BY category;