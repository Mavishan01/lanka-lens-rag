-- PostgreSQL schema for Sri Lanka Tourism Multimodal RAG
-- See docs/sri_lanka_multimodal_rag_guide.md section 4 for full explanation.

CREATE TABLE attractions (
    id              VARCHAR(20) PRIMARY KEY,
    name            VARCHAR(150) NOT NULL,
    category        VARCHAR(50) NOT NULL,
    district        VARCHAR(80),
    latitude        DOUBLE PRECISION,
    longitude       DOUBLE PRECISION,
    entrance_fee_lkr INTEGER,
    best_season     VARCHAR(80),
    accessibility   VARCHAR(100),
    created_at      TIMESTAMP DEFAULT now()
);


CREATE TABLE waterfall_details (
    attraction_id   VARCHAR(20) PRIMARY KEY REFERENCES attractions(id),
    height_m        NUMERIC
);

CREATE TABLE national_park_details (
    attraction_id     VARCHAR(20) PRIMARY KEY REFERENCES attractions(id),
    area_sq_km        NUMERIC,
    key_species       TEXT[],
    conservation_status TEXT
);

CREATE TABLE beach_details (
    attraction_id   VARCHAR(20) PRIMARY KEY REFERENCES attractions(id),
    activities      TEXT[],
    water_condition VARCHAR(200)
);

CREATE TABLE historical_site_details (
    attraction_id   VARCHAR(20) PRIMARY KEY REFERENCES attractions(id),
    era             VARCHAR(150),
    unesco_status   BOOLEAN,
    religion        VARCHAR(80)
);

CREATE TABLE cultural_village_details (
    attraction_id   VARCHAR(20) PRIMARY KEY REFERENCES attractions,
    community_type  VARCHAR(50),
    traditional_activities  TEXT[]
);

CREATE TABLE urban_activity_details (
    attraction_id   VARCHAR(20) PRIMARY KEY REFERENCES attractions,
    facilities  TEXT[]
);

CREATE TABLE adventure_details (
    attraction_id   VARCHAR(20) PRIMARY KEY REFERENCES attractions,
    duration  VARCHAR(30),
    safety_level  VARCHAR(30)
);

CREATE TABLE viewpoint_details (
    attraction_id   VARCHAR(20) PRIMARY KEY REFERENCES attractions
);

CREATE TABLE images (
    image_id        VARCHAR(30) PRIMARY KEY,
    attraction_id   VARCHAR(20) REFERENCES attractions(id),
    file_path       TEXT,
    caption         TEXT
);
