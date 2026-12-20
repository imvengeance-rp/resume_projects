# Deployment guide

## Local Docker Compose
From the repository root:

```sh
docker compose -f deployment/docker-compose.yml up --build
```

- Transaction API: http://localhost:8081/health
- Matching API: http://localhost:8082/health
- Telemetry API: http://localhost:8000/health and http://localhost:8000/docs

## Free managed hosting: Railway
Use Railway Free instead of an Oracle Cloud VM. Railway's Free plan currently includes a monthly usage allowance and supports up to three services in one project; services sleep when idle and stop when the monthly allowance is exhausted. Check the current account usage before deploying.

Create three Railway services from this repository:

| Service | Dockerfile path | Health check |
|---|---|---|
| transaction-api | `deployment/transaction-api/Dockerfile` | `/health` |
| matching-api | `deployment/matching-api/Dockerfile` | `/health` |
| telemetry-api | `deployment/telemetry-api/Dockerfile` | `/health` |

For each service:
1. Connect the GitHub repository and select the deployment branch.
2. Set the builder to Dockerfile and enter the corresponding path above.
3. Set the health check path to `/health`.
4. Ensure the app listens on `0.0.0.0` and uses Railway's injected `PORT` environment variable.
5. Deploy, then verify the generated `*.up.railway.app` URL with `/health`.

The two Java service templates are in `deployment/railway/`. For telemetry, use the Dockerfile path above. No Oracle VM, SSH key, or OCI account is required.

## Optional Render hosting
The Render Blueprint in `deployment/render.yaml` deploys the telemetry API only. Render Free web services share 750 instance-hours per workspace each month and spin down after 15 minutes without traffic. Use this as an alternative/demo endpoint, not as a promise of three always-on free services.

## Scope and security
These are portfolio demonstration APIs, not production financial, exchange, or telemetry services. All application state is in memory and resets on restart. The matching API accepts and lists orders but does not execute matches; the transaction API is an illustrative in-memory transfer adapter and is not connected to the original ledger implementation; the telemetry API is an illustrative FastAPI ingestion adapter and is not connected to the original ingestion implementation. No authentication, durable persistence, rate limiting, or production observability is supplied. Never send real financial or sensitive data.

## Deployment status
Publishing deployment configuration does not itself provision hosting. Create the Railway services in your account and authorize the repository connection. Live URLs are added only after a real deployment and health check.

## CI/CD setup
The repository CI workflow compiles the Java adapters, runs Java HTTP smoke checks, runs the telemetry API tests, and builds the three Docker images on pushes and pull requests.

A separate manual workflow is available at **Actions → Manual deployment** for the optional Render telemetry deploy hook. Add repository secret `RENDER_DEPLOY_HOOK` using the deploy hook URL from your Render service.

Do not put credentials in source control. Railway account, project, environment, and service identifiers are account-specific and are not committed.
