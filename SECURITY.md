# Security policy

## Safe public inputs

Use only synthetic, public, or properly authorized test identifiers with the mock services. Do not add credentials, tokens, private endpoints, customer content, audio, transcripts, prompts, logs, model weights, or production configuration to issues, pull requests, fixtures, or examples.

## Local demo boundary

The FastAPI and Docker services are for local development. They intentionally omit authentication, rate limiting, transport configuration, tenancy controls, secret management, telemetry redaction, and production hardening.

## Reporting

Report a suspected vulnerability privately to the repository owner with a minimal reproduction and redacted evidence. Do not include a live credential or private service address in a report.
