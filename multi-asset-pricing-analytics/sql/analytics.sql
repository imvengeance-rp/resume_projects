-- SQLite analytical query pack for multi-asset pricing controls.
-- Tables are populated from normalized price observations. Prices are TEXT in
-- staging to preserve exact decimal strings; cast to REAL only for analytics
-- where approximate numeric comparison is acceptable.

CREATE TABLE IF NOT EXISTS vendor_prices (
    instrument_id TEXT NOT NULL,
    asset_class TEXT NOT NULL,
    currency TEXT NOT NULL,
    price TEXT NOT NULL,
    as_of TEXT NOT NULL,
    PRIMARY KEY (instrument_id)
);

CREATE TABLE IF NOT EXISTS internal_prices (
    instrument_id TEXT NOT NULL,
    asset_class TEXT NOT NULL,
    currency TEXT NOT NULL,
    price TEXT NOT NULL,
    as_of TEXT NOT NULL,
    PRIMARY KEY (instrument_id)
);

CREATE TABLE IF NOT EXISTS price_history (
    instrument_id TEXT NOT NULL,
    asset_class TEXT NOT NULL,
    currency TEXT NOT NULL,
    price TEXT NOT NULL,
    source TEXT NOT NULL,
    as_of TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_price_history_instrument_time
    ON price_history (instrument_id, as_of DESC);
CREATE INDEX IF NOT EXISTS idx_price_history_asset_time
    ON price_history (asset_class, as_of DESC);

-- 1. Vendor-versus-internal reconciliation.
-- Returns matched instruments, missing records, and price breaks. The
-- tolerance is supplied as :tolerance. Round the absolute difference to six
-- decimal places before comparison to avoid binary floating-point edge errors.
WITH combined AS (
    SELECT v.instrument_id, v.asset_class, v.currency,
           CAST(v.price AS REAL) AS vendor_price,
           CAST(i.price AS REAL) AS internal_price,
           v.as_of AS vendor_as_of, i.as_of AS internal_as_of,
           CASE WHEN i.instrument_id IS NULL THEN 'missing_internal'
                WHEN ROUND(ABS(CAST(v.price AS REAL) - CAST(i.price AS REAL)), 6) > :tolerance
                    THEN 'price_break'
                ELSE 'match' END AS reconciliation_status
    FROM vendor_prices v
    LEFT JOIN internal_prices i USING (instrument_id)
    UNION ALL
    SELECT i.instrument_id, i.asset_class, i.currency,
           NULL, CAST(i.price AS REAL), NULL, i.as_of,
           'missing_vendor'
    FROM internal_prices i
    LEFT JOIN vendor_prices v USING (instrument_id)
    WHERE v.instrument_id IS NULL
)
SELECT instrument_id, asset_class, currency, vendor_price, internal_price,
       ROUND(ABS(vendor_price - internal_price), 6) AS absolute_difference,
       vendor_as_of, internal_as_of, reconciliation_status
FROM combined
ORDER BY CASE reconciliation_status
             WHEN 'price_break' THEN 1
             WHEN 'missing_vendor' THEN 2
             WHEN 'missing_internal' THEN 3 ELSE 4 END,
         instrument_id;

-- 2. Latest observation per instrument and source using ROW_NUMBER().
WITH ranked AS (
    SELECT instrument_id, asset_class, currency, price, source, as_of,
           ROW_NUMBER() OVER (
               PARTITION BY instrument_id, source
               ORDER BY as_of DESC
           ) AS recency_rank
    FROM price_history
)
SELECT instrument_id, asset_class, currency, source, price, as_of
FROM ranked
WHERE recency_rank = 1
ORDER BY asset_class, instrument_id, source;

-- 3. Detect unusually large sequential price movements with LAG().
-- :move_threshold is a decimal fraction, e.g. 0.05 for 5%.
WITH ordered_prices AS (
    SELECT instrument_id, asset_class, currency, source, price, as_of,
           LAG(CAST(price AS REAL)) OVER (
               PARTITION BY instrument_id, source
               ORDER BY as_of
           ) AS previous_price
    FROM price_history
),
movements AS (
    SELECT *,
           (CAST(price AS REAL) - previous_price) /
             NULLIF(previous_price, 0) AS return_fraction
    FROM ordered_prices
    WHERE previous_price IS NOT NULL
)
SELECT instrument_id, asset_class, currency, source, as_of,
       previous_price, CAST(price AS REAL) AS current_price,
       ROUND(return_fraction * 100, 4) AS change_pct
FROM movements
WHERE ABS(return_fraction) >= :move_threshold
ORDER BY ABS(return_fraction) DESC, instrument_id;

-- 4. Feed freshness monitoring. Count only the latest row per instrument and
-- source, matching Query 2's definition of the current feed observation.
-- :as_of_utc is an ISO-8601 UTC timestamp; :max_age_hours defines the limit.
WITH ranked AS (
    SELECT instrument_id, asset_class, currency, price, source, as_of,
           ROW_NUMBER() OVER (
               PARTITION BY instrument_id, source
               ORDER BY as_of DESC
           ) AS recency_rank
    FROM price_history
),
latest AS (
    SELECT instrument_id, asset_class, currency, price, source, as_of
    FROM ranked
    WHERE recency_rank = 1
)
SELECT source, asset_class, COUNT(*) AS instruments_checked,
       SUM(CASE
           WHEN (julianday(:as_of_utc) - julianday(as_of)) * 24 > :max_age_hours
           THEN 1 ELSE 0 END) AS stale_instruments,
       ROUND(MAX((julianday(:as_of_utc) - julianday(as_of)) * 24), 2)
           AS oldest_age_hours
FROM latest
GROUP BY source, asset_class
ORDER BY stale_instruments DESC, source, asset_class;

-- 5. Daily control summary by instrument, asset class, and currency.
-- Keeping instrument_id in the grouping avoids averaging unrelated instruments.
SELECT substr(as_of, 1, 10) AS pricing_date, instrument_id,
       asset_class, currency,
       COUNT(*) AS observations,
       ROUND(AVG(CAST(price AS REAL)), 6) AS average_observed_price,
       MIN(CAST(price AS REAL)) AS minimum_price,
       MAX(CAST(price AS REAL)) AS maximum_price
FROM price_history
GROUP BY substr(as_of, 1, 10), instrument_id, asset_class, currency
ORDER BY pricing_date DESC, asset_class, instrument_id, currency;
