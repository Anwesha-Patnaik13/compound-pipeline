-- validate.sql - each check returns the BAD rows. Zero rows = pass.
-- Every check is labelled with "-- name:" so Python can find it.

-- name: weight_mismatch
SELECT c.cid, c.name, c.pubchem_weight, d.mol_weight
FROM compounds c
JOIN descriptors d ON c.cid = d.cid
WHERE ABS(c.pubchem_weight - d.mol_weight) > 0.1;

-- name: missing_descriptors
SELECT c.cid, c.name
FROM compounds c
LEFT JOIN descriptors d ON c.cid = d.cid
WHERE d.cid IS NULL;

-- name: orphan_descriptors
SELECT d.cid
FROM descriptors d
LEFT JOIN compounds c ON c.cid = d.cid
WHERE c.cid IS NULL;

-- name: empty_formula
SELECT cid, name
FROM compounds
WHERE formula IS NULL OR length(trim(formula)) = 0;

-- name: lipinski_flag
SELECT c.cid, c.name, d.mol_weight, d.logp, d.hbd, d.hba
FROM compounds c
JOIN descriptors d ON c.cid = d.cid
WHERE (d.mol_weight > 500)
   OR (d.logp > 5)
   OR (d.hbd > 5)
   OR (d.hba > 10);