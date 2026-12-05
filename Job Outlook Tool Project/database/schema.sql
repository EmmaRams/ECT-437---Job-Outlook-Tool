PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS occupations (
    soc TEXT NOT NULL PRIMARY KEY,
    title TEXT NOT NULL CHECK(length(trim(title)) > 0)
);

CREATE TABLE IF NOT EXISTS projections (
    soc TEXT NOT NULL REFERENCES occupations(soc),
    state TEXT NOT NULL CHECK(state IN ('IN', 'OH')),
    base_year INTEGER NOT NULL,
    end_year INTEGER NOT NULL CHECK(end_year > base_year),
    base_jobs INTEGER NOT NULL CHECK(base_jobs >= 0),
    projected_jobs INTEGER NOT NULL CHECK(projected_jobs >= 0),
    growth_pct REAL NOT NULL CHECK(growth_pct >= -100),
    annual_openings INTEGER NOT NULL CHECK(annual_openings >= 0),
    source_url TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    PRIMARY KEY (soc, state, base_year, end_year)
);

CREATE TABLE IF NOT EXISTS wages (
    soc TEXT NOT NULL REFERENCES occupations(soc),
    state TEXT NOT NULL CHECK(state IN ('IN', 'OH')),
    wage_year INTEGER NOT NULL,
    wage_month INTEGER NOT NULL CHECK(wage_month BETWEEN 1 AND 12),
    p25 INTEGER CHECK(p25 >= 0),
    median INTEGER CHECK(median >= 0),
    p75 INTEGER CHECK(p75 >= 0),
    source_url TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    CHECK(p25 IS NULL OR median IS NULL OR p25 <= median),
    CHECK(median IS NULL OR p75 IS NULL OR median <= p75),
    CHECK(p25 IS NULL OR p75 IS NULL OR p25 <= p75),
    PRIMARY KEY (soc, state, wage_year, wage_month)
);

PRAGMA user_version = 1;
