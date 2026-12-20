from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from threading import Lock
from typing import Any

@dataclass(frozen=True)
class Event:
    event_id: str
    device_id: str
    timestamp: datetime
    value: float

class TelemetryIngestor:
    """Thread-safe in-memory ingestion core with validation, deduplication and per-device ordering."""
    def __init__(self):
        self._lock=Lock(); self._seen: set[str]=set(); self._last: dict[str,datetime]={}
        self._accepted: list[Event]=[]; self._rejected: list[dict[str,str]]=[]
    def ingest(self, payload: dict[str,Any]) -> str:
        try:
            eid=payload.get('event_id'); did=payload.get('device_id'); raw=payload.get('timestamp'); value=payload.get('value')
            if not isinstance(eid,str) or not eid.strip(): raise ValueError('event_id_required')
            if not isinstance(did,str) or not did.strip(): raise ValueError('device_id_required')
            if not isinstance(raw,str): raise ValueError('timestamp_required')
            ts=datetime.fromisoformat(raw.replace('Z','+00:00'))
            if ts.tzinfo is None: raise ValueError('timezone_required')
            if isinstance(value,bool) or not isinstance(value,(int,float)): raise ValueError('numeric_value_required')
            if value != value or value in (float('inf'),float('-inf')): raise ValueError('finite_value_required')
            event=Event(eid,did,ts.astimezone(timezone.utc),float(value))
            with self._lock:
                if eid in self._seen: raise ValueError('duplicate_event')
                previous=self._last.get(did)
                if previous and event.timestamp < previous: raise ValueError('out_of_order_event')
                self._seen.add(eid); self._last[did]=event.timestamp; self._accepted.append(event)
            return 'accepted'
        except (ValueError,TypeError,OverflowError) as exc:
            reason=str(exc) or 'invalid_payload'
            with self._lock: self._rejected.append({'reason':reason})
            return 'rejected'
    def metrics(self):
        with self._lock:
            return {'accepted':len(self._accepted),'rejected':len(self._rejected),'devices':len(self._last),'duplicates':sum(x['reason']=='duplicate_event' for x in self._rejected),'out_of_order':sum(x['reason']=='out_of_order_event' for x in self._rejected)}
    @property
    def accepted(self):
        with self._lock:return tuple(self._accepted)
