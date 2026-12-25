# Distributed Manufacturing Event Analytics

A local event-streaming prototype for manufacturing operations. It publishes synthetic work-order events to a Kafka-compatible broker (Redpanda), consumes them, validates and enriches the records, then indexes accepted events in Elasticsearch for searchable operational history.

## Architecture
```text
sample_data/events.jsonl
        |
        v
 Python producer ----> Redpanda topic: manufacturing-events
                               |
                               v
                         Python consumer
                               |
                    validation + normalization
                               |
                               v
                       Elasticsearch index
                               |
                   search / aggregation queries
```

## Run the stack
Requirements: Docker Compose v2 and Python 3.10+.

```bash
docker compose up -d
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.pipeline publish --file sample_data/events.jsonl
python -m src.pipeline consume --max-messages 100
python -m src.pipeline search --work-order WO-2001
```

Redpanda exposes Kafka API at `localhost:9092`; Elasticsearch is available at `http://localhost:9200`. The consumer creates the topic and index if needed. The sample file is intentionally synthetic.

## Tests
```bash
pip install -r requirements.txt
pytest -q
```
The unit tests cover validation, deterministic document IDs, normalization, and query construction without requiring Docker. For end-to-end verification, run the stack and commands above, then search for `WO-2001`.

## Operational considerations
- Consumer group and offset behavior are configurable through environment variables.
- Event IDs are used as Elasticsearch document IDs, making replayed indexing idempotent.
- Invalid messages are skipped with structured reason codes; raw payloads are not logged.
- Elasticsearch mappings are explicit for timestamps, quantities, statuses, and identifiers.
- For production: add broker authentication/TLS, Elasticsearch credentials/TLS, dead-letter topics, schema registry, retry/backoff policy, bounded retention, monitoring, and access controls.

This is a local educational integration prototype, not a production manufacturing system. No external broker, Elasticsearch cluster, or enterprise source system is provisioned. Kafka and Elasticsearch integration is implemented in code and Docker Compose; successful live end-to-end operation must be verified in an environment with Docker available.
