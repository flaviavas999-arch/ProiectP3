-- Spatial index for emergency stations
CREATE INDEX IF NOT EXISTS idx_emergency_stations_geom
ON emergency_stations
USING GIST (geom);
-- Spatial index for critical infrastructure
CREATE INDEX IF NOT EXISTS idx_critical_infrastructure_geom
ON critical_infrastructure
USING GIST (geom);
-- ============================================================
-- ROAD NODES INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_road_nodes_geom
ON road_nodes USING GIST (geom);

CREATE INDEX IF NOT EXISTS idx_road_nodes_type
ON road_nodes (node_type);


-- ============================================================
-- ROADS INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_roads_geom
ON roads USING GIST (geom);

CREATE INDEX IF NOT EXISTS idx_roads_osm_id
ON roads (osm_id);

CREATE INDEX IF NOT EXISTS idx_roads_highway
ON roads (highway);
CREATE INDEX IF NOT EXISTS idx_administrative_units_geom
ON administrative_units USING GIST (geom);

CREATE INDEX IF NOT EXISTS idx_study_area_geom
ON study_area USING GIST (geom);