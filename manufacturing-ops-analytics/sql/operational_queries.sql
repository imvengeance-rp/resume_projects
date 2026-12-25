-- 1. Daily throughput and rejected quantity by site.
SELECT date_trunc('day', event_time) AS event_day, site,
       SUM(quantity) FILTER (WHERE status = 'COMPLETED') AS completed_units,
       SUM(quantity) FILTER (WHERE status = 'REJECTED') AS rejected_units
FROM manufacturing_events
GROUP BY 1, 2 ORDER BY 1, 2;

-- 2. Work-in-progress backlog by work center.
SELECT site, work_center, COUNT(*) AS open_events,
       SUM(quantity) AS units_in_progress
FROM manufacturing_events
WHERE status IN ('RECEIVED', 'IN_PROGRESS')
GROUP BY site, work_center
ORDER BY units_in_progress DESC;

-- 3. Defect rate by site (guard against division by zero).
SELECT site,
       SUM(quantity) FILTER (WHERE status = 'REJECTED')::numeric
         / NULLIF(SUM(quantity), 0) AS rejected_unit_ratio
FROM manufacturing_events
GROUP BY site;

-- 4. Find repeated serial-number events and order their history.
WITH serial_history AS (
  SELECT serial_number, event_id, status, event_time,
         LAG(status) OVER (PARTITION BY serial_number ORDER BY event_time) AS prior_status
  FROM manufacturing_events
)
SELECT * FROM serial_history
WHERE prior_status IS NOT NULL
ORDER BY serial_number, event_time;

-- 5. Identify event-volume spikes by site using a rolling 7-day baseline.
WITH daily AS (
  SELECT site, date_trunc('day', event_time) AS day, COUNT(*) AS event_count
  FROM manufacturing_events GROUP BY site, 2
), scored AS (
  SELECT site, day, event_count,
         AVG(event_count) OVER (PARTITION BY site ORDER BY day
           ROWS BETWEEN 7 PRECEDING AND 1 PRECEDING) AS prior_7_day_avg
  FROM daily
)
SELECT * FROM scored
WHERE prior_7_day_avg IS NOT NULL
  AND event_count > prior_7_day_avg * 1.5;
