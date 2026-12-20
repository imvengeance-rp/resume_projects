# Deployment security notes

- Never commit `DATABASE_URL`, `API_KEY`, passwords, or provider tokens.
- Set secrets in each hosting provider's service-level environment variable settings.
- Use separate API keys for transaction, matching, and telemetry services.
- Rotate keys immediately if they are exposed.
- Keep health endpoints unauthenticated but return no infrastructure details.
- Require `X-API-Key` for all data-changing and data-reading routes.
- Require `Idempotency-Key` for transfer creation; reject missing keys.
- Do not use these demo services with real financial, trading, or sensitive telemetry data until independently security-reviewed.
