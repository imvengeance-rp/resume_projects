# Microsoft Software Engineering Apprentice — Validated Project Portfolio

Three runnable educational prototypes with source and repeatable tests.

## 1. Secure Financial Transaction Platform (Java 21)
- Thread-safe in-memory double-entry transfer ledger using `BigDecimal`.
- Validates accounts, positive decimal amounts, insufficient funds, and idempotency-key reuse.
- Synchronizes transfer operations; checks balance conservation and concurrent duplicate replay behavior.
- Scope: core ledger simulation only. No Spring Boot HTTP layer, authentication, authorization, database persistence, or durable audit store is included.

## 2. Concurrent Order Matching Engine (Java 21)
- Price-time priority order book using priority queues and a hash map.
- Supports crossing orders, partial fills, cancellation, invalid-order rejection, and synchronized concurrent submissions.
- Scope: in-memory single-process simulator; not a production exchange, distributed matcher, or low-latency benchmark.

## 3. Cloud-Edge Telemetry Ingestion Core (Python 3)
- Thread-safe event ingestion with payload, timestamp, numeric-value, duplicate-ID, and per-device ordering validation.
- Tracks accepted/rejected counts, duplicate events, out-of-order events, and device counts.
- Scope: in-memory ingestion core. No deployed FastAPI service, durable queue, database, cloud deployment, or external monitoring stack is included.

## Run validation

```bash
cd transaction-platform
javac -Xlint:all -d out $(find src -name '*.java')
java -cp out com.ayush.ledger.LedgerTest

cd ../order-matching-engine
javac -Xlint:all -d out $(find src -name '*.java')
java -cp out com.ayush.matching.MatchingEngineTest

cd ../telemetry-platform
python -m pytest -q
```

The Java code uses only the JDK and therefore compiles without Maven or external downloads. Python tests require pytest.
