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
