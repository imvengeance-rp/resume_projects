# Validation Report

## GitHub Actions — remote CI result

- Workflow: [Portfolio CI](https://github.com/imvengeance-rp/resume_projects/actions/workflows/ci.yml)
- Run: [#1 — successful](https://github.com/imvengeance-rp/resume_projects/actions/runs/50678244977)
- Trigger: push to `main`
- Commit: `8d0c22109b3e7d6a8d878e345d136333fef844a8`
- Overall status: **completed / success**
- Java 21 job: **success** — both Java projects compiled and both regression harnesses completed.
- Python 3.13 job: **success** — telemetry pytest suite completed.
- Both jobs and every listed step reported success in GitHub Actions.

## Local validation results

| Project | Toolchain | Result |
|---|---|---|
| Secure Financial Transaction Platform | OpenJDK 21; `javac -Xlint:all`; executable assertion harness | PASS: 8 checks; 4,000 concurrent transfer attempts across 16 threads; 50 same-key requests yielded exactly 1 posting; total balance remained 20,000.00; no negative balances |
| Concurrent Order Matching Engine | OpenJDK 21; `javac -Xlint:all`; executable assertion harness | PASS: 11 checks; 1,000 concurrent submissions; 30,000-order workload; 15,000 fills; 42 ms in this local rerun (environment-specific, not a stable performance claim) |
| Cloud-Edge Telemetry Ingestion Core | Python 3.13; pytest | PASS: 7 tests; 50,000-event workload; 50,000 accepted, 0 rejected in that workload; duplicate and out-of-order rejection tested separately |

## Scope and limitations

These are local, in-memory prototypes. The results establish that the included code compiles/runs and passes the included tests in the environments described above. GitHub Actions independently confirmed the committed repository's Java compile/regression steps and Python pytest suite. They do not establish production readiness, cloud availability, security certification, durable persistence, distributed correctness, or real-world service-level performance. The transaction platform is a Java core and not a Spring Boot application; the telemetry platform is a Python ingestion core and not a deployed FastAPI service. The 42 ms matching-engine timing is a single local run and should not be used as a general latency claim.


## Deployment adapter validation

The deployment branch adds three separate HTTP demonstration adapters:
- Java 21 transaction adapter: `GET /health`, `GET /accounts/{id}`, and `POST /transactions/transfer`.
- Java 21 matching adapter: `GET /health`, `POST /orders`, and `GET /orders`. It accepts and lists orders; it does not run matching or generate fills.
- Python FastAPI telemetry adapter: `GET /health`, `POST /telemetry/events`, and `GET /metrics`.

The extended GitHub Actions workflow compiles both Java adapters, runs the telemetry API tests, and builds all three Docker images. Results must be taken from the workflow run for this branch; configuration being committed is not itself evidence of a successful build or a cloud deployment.

### Deployment adapter limitations

These adapters are intentionally separate from the original core implementations and are not a production integration. All state is process-local and lost on restart. There is no authentication, durable storage, distributed coordination, financial-grade idempotency, matching-engine execution, rate limiting, or production observability. Render, Railway, and OCI manifests/documentation are supplied, but no cloud resources or live URLs are created automatically.


### Local deployment-adapter checks (model execution environment)

- Java 21 transaction API: compiled successfully; HTTP smoke checks passed for health, a 10.00 transfer, and the updated 990.00 source balance.
- Java 21 matching API: compiled successfully; HTTP smoke checks passed for health, order submission, and order listing.
- FastAPI telemetry API: **3 tests passed** (health, ingestion/metrics, duplicate rejection).
- Docker image builds: not run locally because Docker Engine is unavailable in this execution environment. The extended GitHub Actions workflow contains all three image-build commands; its remote result must be checked before treating image builds as verified.
