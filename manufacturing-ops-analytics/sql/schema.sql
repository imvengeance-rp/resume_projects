CREATE TABLE manufacturing_events (
    event_id       TEXT PRIMARY KEY,
    serial_number  TEXT NOT NULL,
    site           TEXT NOT NULL,
    work_center    TEXT NOT NULL,
    event_time     TIMESTAMPTZ NOT NULL,
    status         TEXT NOT NULL CHECK (status IN ('RECEIVED','IN_PROGRESS','COMPLETED','REJECTED')),
    defect_code    TEXT,
    quantity       INTEGER NOT NULL CHECK (quantity >= 0),
    ingested_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_events_site_time ON manufacturing_events (site, event_time);
CREATE INDEX idx_events_status_time ON manufacturing_events (status, event_time);
CREATE INDEX idx_events_serial_time ON manufacturing_events (serial_number, event_time);
