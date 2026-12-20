# Deployment guide

## Local Docker Compose
From the repository root:

```sh
docker compose -f deployment/docker-compose.yml up --build
```

- Transaction API: http://localhost:8081/health
- Matching API: http://localhost:8082/health
- Telemetry API: http://localhost:8000/health and http://localhost:8000/docs

## Managed hosting
- Render: create a Blueprint from this repository and select `deployment/render.yaml` for the telemetry service.
- Railway: create two services from this repository. Set each service's Dockerfile path to `deployment/transaction-api/Dockerfile` and `deployment/matching-api/Dockerfile` respectively. Set the healthcheck path to `/health`.
- Configure the platform to provide the `PORT` environment variable. Do not commit secrets.

## Oracle Cloud Infrastructure (OCI) VM
1. Provision an eligible Ubuntu VM and configure its network security list / NSG to allow inbound TCP 22 and 80/443 only.
2. Install Docker Engine and the Compose plugin.
3. Clone this repository and run `docker compose -f deployment/docker-compose.yml up -d --build`.
4. For public access, place a TLS reverse proxy (for example Caddy) in front of the services; do not expose application ports 8000/8080 directly to the internet.
5. Configure DNS, TLS, firewall rules, backups, and monitoring. This repository does not create OCI resources automatically.

## Scope and security
These are portfolio demonstration APIs, not production financial, exchange, or telemetry services. All application state is in memory and resets on restart. The matching API accepts and lists orders but does not execute matches; the transaction API is an illustrative in-memory transfer adapter and is not connected to the original ledger implementation; the telemetry API is an illustrative FastAPI ingestion adapter and is not connected to the original ingestion implementation. No authentication, durable persistence, rate limiting, or production observability is supplied. Never send real financial or sensitive data.

## Deployment status
Publishing deployment configuration does not itself provision hosting. Create the Render, Railway, and OCI resources in your accounts and supply any required platform secrets manually. Live URLs are added only after a real deployment and health check.


## CI/CD setup

The repository CI workflow compiles the Java adapters, runs Java HTTP smoke checks, runs the telemetry API tests, and builds the three Docker images on pushes and pull requests.

A separate manual workflow is available at **Actions → Manual deployment**:
- Render: add repository secret `RENDER_DEPLOY_HOOK` using the deploy hook URL from your Render service.
- OCI: add secrets `OCI_HOST`, `OCI_USER`, `OCI_SSH_KEY`, and `OCI_KNOWN_HOSTS`; add repository variable `OCI_REPO_DIR` containing the absolute path to the cloned repository on the VM. The VM must have Docker Compose installed and the deployment branch merged to the branch checked out there.
- Railway: create the two services from the repository and configure their Dockerfile paths as listed above. The included Railway service config JSON files are templates; Railway project/service credentials and IDs are account-specific and are not committed.

Do not put credentials in source control. The manual deployment workflow only triggers Render or runs the OCI remote compose command after the corresponding secrets are configured.
