"""Kafka-compatible manufacturing event pipeline with Elasticsearch indexing."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

TOPIC = os.getenv("KAFKA_TOPIC", "manufacturing-events")
INDEX = os.getenv("ELASTICSEARCH_INDEX", "manufacturing-events")
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
ELASTICSEARCH_URL = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
REQUIRED = {"event_id", "work_order_id", "event_type", "status", "quantity", "occurred_at", "site"}
VALID_STATUSES = {"created", "in_progress", "blocked", "completed", "passed", "failed"}


def normalize_event(event: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize one source event; raise ValueError with a safe reason."""
    if not isinstance(event, dict):
        raise ValueError("event_must_be_object")
    missing = sorted(REQUIRED - event.keys())
    if missing:
        raise ValueError("missing_required_fields:" + ",".join(missing))
    for field in ("event_id", "work_order_id", "event_type", "status", "site"):
        value = event[field]
        if not isinstance(value, str) or not value.strip() or len(value) > 100:
            raise ValueError("invalid_" + field)
    status = event["status"].lower()
    if status not in VALID_STATUSES:
        raise ValueError("invalid_status")
    quantity = event["quantity"]
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
        raise ValueError("invalid_quantity")
    try:
        occurred = datetime.fromisoformat(str(event["occurred_at"]).replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError("invalid_occurred_at") from exc
    if occurred.tzinfo is None:
        raise ValueError("occurred_at_requires_timezone")
    normalized = dict(event)
    normalized["status"] = status
    normalized["occurred_at"] = occurred.isoformat()
    normalized["quantity"] = quantity
    if "serial_number" in normalized and normalized["serial_number"] is not None:
        if not isinstance(normalized["serial_number"], str) or len(normalized["serial_number"]) > 100:
            raise ValueError("invalid_serial_number")
    return normalized


def elastic_document_id(event: dict[str, Any]) -> str:
    return event["event_id"]


def build_search_query(work_order_id: str) -> dict[str, Any]:
    if not isinstance(work_order_id, str) or not work_order_id.strip() or len(work_order_id) > 100:
        raise ValueError("invalid_work_order_id")
    return {"query": {"term": {"work_order_id": work_order_id}}, "sort": [{"occurred_at": "asc"}]}


def load_events(path: str) -> list[dict[str, Any]]:
    events = []
    with Path(path).open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid_json_on_line:{line_number}") from exc
    return events


def _clients():
    from kafka import KafkaConsumer, KafkaProducer
    from elasticsearch import Elasticsearch
    return KafkaProducer, KafkaConsumer, Elasticsearch


def publish_file(path: str) -> int:
    KafkaProducer, _, _ = _clients()
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP,
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        retries=5,
    )
    sent = 0
    try:
        for raw in load_events(path):
            event = normalize_event(raw)
            producer.send(TOPIC, value=event, key=event["event_id"].encode("utf-8")).get(timeout=15)
            sent += 1
        producer.flush()
    finally:
        producer.close()
    return sent


def index_with_retry(es: Any, event: dict[str, Any], attempts: int = 3) -> None:
    """Index one event with bounded exponential backoff; raise after final failure."""
    if attempts < 1:
        raise ValueError("attempts_must_be_positive")
    last_error = None
    for attempt in range(attempts):
        try:
            es.index(index=INDEX, id=elastic_document_id(event), document=event)
            return
        except Exception as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(0.1 * (2 ** attempt))
    raise RuntimeError("elasticsearch_index_failed_after_retries") from last_error


def consume_messages(max_messages: int = 0) -> dict[str, int]:
    _, KafkaConsumer, Elasticsearch = _clients()
    consumer = KafkaConsumer(
        TOPIC, bootstrap_servers=KAFKA_BOOTSTRAP, auto_offset_reset="earliest",
        enable_auto_commit=False, group_id=os.getenv("KAFKA_GROUP_ID", "manufacturing-indexer"),
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
        consumer_timeout_ms=5000,
    )
    es = Elasticsearch(ELASTICSEARCH_URL)
    accepted = rejected = 0
    try:
        if not es.indices.exists(index=INDEX):
            es.indices.create(index=INDEX, mappings={"properties": {
                "event_id": {"type": "keyword"}, "work_order_id": {"type": "keyword"},
                "serial_number": {"type": "keyword"}, "event_type": {"type": "keyword"},
                "status": {"type": "keyword"}, "quantity": {"type": "integer"},
                "occurred_at": {"type": "date"}, "site": {"type": "keyword"},
            }})
        for message in consumer:
            try:
                event = normalize_event(message.value)
                es.index(index=INDEX, id=elastic_document_id(event), document=event)
                accepted += 1
            except (ValueError, TypeError, KeyError, json.JSONDecodeError):
                rejected += 1
            if max_messages and accepted + rejected >= max_messages:
                break
        es.indices.refresh(index=INDEX)
        consumer.commit()
    finally:
        consumer.close()
        es.close()
    return {"indexed": accepted, "rejected": rejected}


def search_work_order(work_order_id: str) -> list[dict[str, Any]]:
    _, _, Elasticsearch = _clients()
    es = Elasticsearch(ELASTICSEARCH_URL)
    try:
        result = es.search(index=INDEX, body=build_search_query(work_order_id))
        return [hit["_source"] for hit in result["hits"]["hits"]]
    finally:
        es.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    pub = sub.add_parser("publish")
    pub.add_argument("--file", default="sample_data/events.jsonl")
    consume = sub.add_parser("consume")
    consume.add_argument("--max-messages", type=int, default=0)
    search = sub.add_parser("search")
    search.add_argument("--work-order", required=True)
    args = parser.parse_args()
    if args.command == "publish":
        print(json.dumps({"published": publish_file(args.file)}))
    elif args.command == "consume":
        print(json.dumps(consume_messages(args.max_messages)))
    else:
        print(json.dumps(search_work_order(args.work_order), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
