-- The sightings table (docs/SIGHTINGS-SETUP.md): one row per launch, ZIP and set of things seen. Nothing else is kept: no note, no address.
-- ts (milliseconds) exists only for the hourly cap; day is when it arrived.
CREATE TABLE IF NOT EXISTS sightings (
  launch TEXT NOT NULL,
  zip    TEXT NOT NULL,
  seen   TEXT NOT NULL,
  day    TEXT NOT NULL,
  ts     INTEGER NOT NULL,
  UNIQUE (launch, zip, seen)
);
CREATE INDEX IF NOT EXISTS sightings_ts ON sightings (ts);
