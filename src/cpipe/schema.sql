-- schema.sql - the tables and rules for our compound database

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS compounds (
    cid            INTEGER PRIMARY KEY,
    name           TEXT    NOT NULL CHECK (length(trim(name)) > 0),
    smiles         TEXT    NOT NULL UNIQUE,
    formula        TEXT    NOT NULL,
    pubchem_weight REAL    NOT NULL CHECK (pubchem_weight > 0)
);

CREATE TABLE IF NOT EXISTS descriptors (
    cid        INTEGER PRIMARY KEY,
    mol_weight REAL    NOT NULL,
    logp       REAL    NOT NULL,
    hbd        INTEGER NOT NULL CHECK (hbd >= 0),
    hba        INTEGER NOT NULL CHECK (hba >= 0),
    tpsa       REAL    NOT NULL CHECK (tpsa >= 0),
    FOREIGN KEY (cid) REFERENCES compounds (cid)
);