-- Run this in Neon SQL Editor (neon.tech → SQL Editor → paste → Run)

CREATE TABLE IF NOT EXISTS crypto (
    id          SERIAL PRIMARY KEY,
    symbol      VARCHAR(20),
    name        VARCHAR(100),
    price_usd   FLOAT,
    change_24h  FLOAT,
    market_cap  FLOAT,
    volume_24h  FLOAT,
    fetched_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS finance (
    id          SERIAL PRIMARY KEY,
    symbol      VARCHAR(20),
    name        VARCHAR(100),
    price       FLOAT,
    change_pct  FLOAT,
    fetched_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS economy (
    id           SERIAL PRIMARY KEY,
    country      VARCHAR(100),
    indicator    VARCHAR(100),
    value        FLOAT,
    year         INT,
    fetched_at   TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS energy (
    id          SERIAL PRIMARY KEY,
    commodity   VARCHAR(100),
    price       FLOAT,
    unit        VARCHAR(50),
    source      VARCHAR(100),
    fetched_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS climate (
    id          SERIAL PRIMARY KEY,
    metric      VARCHAR(100),
    value       FLOAT,
    unit        VARCHAR(50),
    location    VARCHAR(100),
    fetched_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS healthcare (
    id          SERIAL PRIMARY KEY,
    indicator   VARCHAR(200),
    country     VARCHAR(100),
    value       FLOAT,
    year        INT,
    fetched_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agriculture (
    id          SERIAL PRIMARY KEY,
    commodity   VARCHAR(100),
    price_index FLOAT,
    month       VARCHAR(20),
    fetched_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS tech (
    id          SERIAL PRIMARY KEY,
    metric      VARCHAR(100),
    value       FLOAT,
    label       VARCHAR(200),
    fetched_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS fetch_log (
    id          SERIAL PRIMARY KEY,
    industry    VARCHAR(50),
    status      VARCHAR(20),
    message     VARCHAR(500),
    fetched_at  TIMESTAMP DEFAULT NOW()
);
