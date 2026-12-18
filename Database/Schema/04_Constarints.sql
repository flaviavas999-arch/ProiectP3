
-- ============================================================
-- CRISSIS ROUTE MANAGER
-- FOREIGN KEY CONSTRAINTS
-- ============================================================

-- Starting node of each road edge
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.table_constraints
        WHERE constraint_name = 'fk_roads_source_node'
          AND table_name = 'roads'
    ) THEN
        ALTER TABLE roads
        ADD CONSTRAINT fk_roads_source_node
        FOREIGN KEY (u)
        REFERENCES road_nodes(node_id);
    END IF;
END $$;


-- Ending node of each road edge
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.table_constraints
        WHERE constraint_name = 'fk_roads_target_node'
          AND table_name = 'roads'
    ) THEN
        ALTER TABLE roads
        ADD CONSTRAINT fk_roads_target_node
        FOREIGN KEY (v)
        REFERENCES road_nodes(node_id);
    END IF;
END $$;
