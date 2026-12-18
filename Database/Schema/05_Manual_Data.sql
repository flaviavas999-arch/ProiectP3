BEGIN;

UPDATE emergency_stations
SET
    total_crews = CASE id
        WHEN 2  THEN 2
        WHEN 3  THEN 5
        WHEN 4  THEN 4
        WHEN 5  THEN 3
        WHEN 6  THEN 2
        WHEN 7  THEN 5
        WHEN 8  THEN 2
        WHEN 9  THEN 3
        WHEN 10 THEN 2
        WHEN 11 THEN 2
        WHEN 12 THEN 0
        WHEN 13 THEN 2
        WHEN 14 THEN 2
        WHEN 15 THEN 5
        WHEN 16 THEN 9
    END,
    available_crews = CASE id
        WHEN 2  THEN 2
        WHEN 3  THEN 5
        WHEN 4  THEN 4
        WHEN 5  THEN 3
        WHEN 6  THEN 2
        WHEN 7  THEN 5
        WHEN 8  THEN 2
        WHEN 9  THEN 3
        WHEN 10 THEN 2
        WHEN 11 THEN 2
        WHEN 12 THEN 0
        WHEN 13 THEN 2
        WHEN 14 THEN 2
        WHEN 15 THEN 5
        WHEN 16 THEN 9
    END
WHERE id BETWEEN 2 AND 16;

COMMIT;