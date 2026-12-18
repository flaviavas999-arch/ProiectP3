
-- =====================================================
-- TABLE: administrative_units
-- =====================================================

CREATE TABLE IF NOT EXISTS administrative_units (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    geom GEOMETRY(MULTIPOLYGON, 32634)
);


-- =====================================================
-- TABLE: emergency_stations
-- =====================================================

CREATE TABLE IF NOT EXISTS emergency_stations (
    id SERIAL PRIMARY KEY,

    osm_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,

    category VARCHAR(20) NOT NULL
        CHECK (category IN ('SAJ', 'ISU', 'HOSPITAL')),

    address VARCHAR(255),
    house_number VARCHAR(20),
    city VARCHAR(100),
    postcode VARCHAR(20),
    operator VARCHAR(255),

    total_crews INTEGER NOT NULL DEFAULT 0,
    available_crews INTEGER NOT NULL DEFAULT 0,

    geom GEOMETRY(POINT, 32634) NOT NULL,

    CONSTRAINT valid_crew_inventory
        CHECK (
            total_crews >= 0
            AND available_crews >= 0
            AND available_crews <= total_crews
        )
);



SELECT
    table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;
SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('administrative_units', 'emergency_stations')
ORDER BY table_name, ordinal_position;
CREATE TABLE IF NOT EXISTS critical_infrastructure (
    id SERIAL PRIMARY KEY,
    osm_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(50) NOT NULL,
    subcategory VARCHAR(100),
    operator VARCHAR(255),
    address VARCHAR(255),
    city VARCHAR(100),
    postcode VARCHAR(20),

    geom GEOMETRY(GEOMETRY, 32634) NOT NULL
);

-- ============================================================
-- ROAD NODES
-- ============================================================

CREATE TABLE IF NOT EXISTS road_nodes (
    node_id BIGINT PRIMARY KEY,

    street_count SMALLINT NOT NULL
        CHECK (street_count >= 0),

    node_type VARCHAR(30)
        CHECK (
            node_type IS NULL OR node_type IN (
                'TRAFFIC_SIGNALS',
                'GIVE_WAY',
                'STOP',
                'CROSSING',
                'MINI_ROUNDABOUT',
                'TURNING_CIRCLE',
                'TURNING_LOOP'
            )
        ),

    geom GEOMETRY(POINT, 32634) NOT NULL
);


-- ============================================================
-- ROADS
-- ============================================================

CREATE TABLE IF NOT EXISTS roads (
    u BIGINT NOT NULL,
    v BIGINT NOT NULL,
    key INTEGER NOT NULL,

    osm_id BIGINT NOT NULL,
    highway VARCHAR(50) NOT NULL,
    name VARCHAR(255),
    oneway BOOLEAN NOT NULL,
    reversed BOOLEAN NOT NULL,

    maxspeed_kmh NUMERIC(5,1) NOT NULL
        CHECK (maxspeed_kmh > 0),

    emergency_speed_kmh NUMERIC(5,1) NOT NULL
        CHECK (emergency_speed_kmh > maxspeed_kmh),

    length_m DOUBLE PRECISION NOT NULL
        CHECK (length_m > 0),

    travel_time_s DOUBLE PRECISION NOT NULL
        CHECK (travel_time_s > 0),

    emergency_time_s DOUBLE PRECISION NOT NULL
        CHECK (emergency_time_s > 0),

    geom GEOMETRY(LINESTRING, 32634) NOT NULL,

    PRIMARY KEY (u, v, key)
);
ALTER TABLE administrative_units
ADD COLUMN IF NOT EXISTS osm_id BIGINT UNIQUE;

CREATE TABLE IF NOT EXISTS study_area (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    geom GEOMETRY(POLYGON, 32634) NOT NULL
);