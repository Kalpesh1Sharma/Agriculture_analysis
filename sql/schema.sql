--
CREATE TABLE IF NOT EXISTS commodities (
    commodity_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    category TEXT
);

CREATE TABLE IF NOT EXISTS sources (
    source_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    url TEXT,
    reliability_score REAL
);

CREATE TABLE IF NOT EXISTS price_data (
    price_id INTEGER PRIMARY KEY AUTOINCREMENT,
    commodity_id INTEGER,
    source_id INTEGER,
    price REAL,
    unit TEXT,
    date TEXT,
    FOREIGN KEY (commodity_id) REFERENCES commodities(commodity_id),
    FOREIGN KEY (source_id) REFERENCES sources(source_id)
);

CREATE TABLE IF NOT EXISTS daily_aggregates (
    commodity_id INTEGER,
    date TEXT,
    avg_price REAL,
    min_price REAL,
    max_price REAL,
    std_dev REAL,
    PRIMARY KEY (commodity_id, date),
    FOREIGN KEY (commodity_id) REFERENCES commodities(commodity_id)
);