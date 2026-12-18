
-- ============================================================
-- CRISSIS ROUTE MANAGER
-- INITIAL EMERGENCY CREW INVENTORY
-- ============================================================

BEGIN;

CREATE TEMP TABLE seed_inventory (
    osm_id VARCHAR(50) PRIMARY KEY,
    total_crews INTEGER NOT NULL CHECK (total_crews >= 0)
) ON COMMIT DROP;

INSERT INTO seed_inventory (osm_id, total_crews)
VALUES
    ('relation/1404199',       2),
    ('way/24565502',           5),
    ('way/110579924',          4),
    ('way/194916509',          3),
    ('way/194942654',          2),
    ('way/195274060',          5),
    ('way/428627454',          2),
    ('way/428633670',          3),
    ('way/472299660',          2),
    ('way/571303380',          2),
    ('way/926894538',          0),
    ('way/1035354361',         2),
    ('way/1069687471',         2),
    ('way/1537770685',         5),
    ('way/1539168405',         9);

DO $$
DECLARE
    matched_count INTEGER;
BEGIN
    SELECT COUNT(*)
    INTO matched_count
    FROM emergency_stations es
    JOIN seed_inventory si ON es.osm_id = si.osm_id;

    IF matched_count <> 15 THEN
        RAISE EXCEPTION
            'Crew inventory seed error: expected 15 stations, found %.',
            matched_count;
    END IF;
END $$;

UPDATE emergency_stations AS es
SET
    total_crews = si.total_crews,
    available_crews = si.total_crews
FROM seed_inventory AS si
WHERE es.osm_id = si.osm_id
  AND es.total_crews = 0
  AND es.available_crews = 0;

COMMIT;
