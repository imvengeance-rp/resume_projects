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
The unit tests cover validation, deterministic document IDs, normalization, query construction, retry recovery, retry exhaustion, and bounded benchmark generation without requiring Docker. The latest GitHub Actions integration starts Redpanda and Elasticsearch, publishes 100 deterministic events, consumes and indexes all 100 with zero rejections, verifies the Elasticsearch document count, and checks work-order search results. [Successful benchmark workflow run](https://github.com/imvengeance-rp/resume_projects/actions/runs/51845886396).

## Verified CI benchmark\n\nA 100-event synthetic workload was measured on a GitHub-hosted runner: 100 events published and indexed, zero rejected, 0.84 seconds to publish (119.05 events/second), and 1.12 seconds to consume and index (89.29 events/second). The CI artifact contains the raw measurement JSON. These are single-run indicative measurements on ephemeral CI infrastructure, not production capacity or a repeatable performance guarantee. [Benchmark workflow and artifact](https://github.com/imvengeance-rp/resume_projects/actions/runs/51845877648).\n\n## Operational considerations
- Consumer group and offset behavior are configurable through environment variables.
- Event IDs are used as Elasticsearch document IDs, making replayed indexing idempotent.
- Invalid messages are skipped with structured reason codes; raw payloads are not logged.
- Elasticsearch mappings are explicit for timestamps, quantities, statuses, and identifiers.
- Elasticsearch indexing retries transient failures up to three times with exponential backoff; if all attempts fail, the consumer exits without committing offsets so the event can be redelivered.
- For production: add broker authentication/TLS, Elasticsearch credentials/TLS, dead-letter topics, schema registry, bounded retention, monitoring, and access controls.

This is an educational integration prototype, not a production manufacturing system. The broker-to-search flow is verified in an ephemeral GitHub Actions environment; no persistent external broker, Elasticsearch cluster, or enterprise source system is provisioned.
