# GX10 Multiservice Inference Lab

Local STT and structured-JSON service lab for exercising request orchestration, unified-memory planning, and concurrency behavior without a GPU, model download, credential, or private input.

It matters because a multi-service AI stack needs more than one inference endpoint: it needs a repeatable request contract, memory admission checks, health signals, and a way to compare failure behavior before a real runtime is introduced.

## Run it

```bash
python -m pip install -e ".[dev]"
python -m gx10_lab demo --output examples/demo-output.json
python -m gx10_lab benchmark-card --output examples/benchmark-card.generated.md
python -m unittest discover -s tests -v
```

The demo runs the in-process mock STT service, mock structured-JSON service, request orchestrator, eight-node inventory validation, and the required 1/2/4/8/12/16 concurrency matrix. It writes a JSON result and a generated Markdown benchmark-card artifact.

Expected output includes a valid synthetic transcript, schema-valid structured JSON, a memory-budget decision, and a simulated load matrix. See [the committed demo output](examples/demo-output.json) and [generated benchmark card](examples/benchmark-card.generated.md).

## What is real, mock, or optional?

- **Real in this repository:** request validation, orchestration, concurrent workload execution, health endpoints, JSON schema checks, inventory parsing, memory arithmetic, report generation, tests, and Docker images.
- **Mock by default:** STT text, LLM output, latency, throughput, memory estimates, and fault injection. Every generated load metric is labelled simulated and is not a hardware benchmark.
- **Optional boundaries:** Faster-Whisper and vLLM OpenAI-compatible adapters. They are interfaces only; no endpoint is contacted and no model is bundled.

## Product surface

- **Mock STT service** — `POST /v1/transcriptions` returns deterministic synthetic timestamped segments from a non-sensitive fixture ID.
- **Mock structured-JSON service** — `POST /v1/structured` produces and validates a small JSON contract with evidence segment IDs.
- **Request orchestrator** — `POST /v1/run` performs both steps and returns one auditable result.
- **Load harness** — `POST /v1/load` and `python -m gx10_lab load` execute concurrent requests and report simulated p50/p95, throughput, JSON-validity, and failure rate.
- **Capacity guard** — `python -m gx10_lab budget` checks a requested service allocation against an explicit reserve.

## CLI

```bash
# Required matrix: 1, 2, 4, 8, 12, and 16 concurrent mock requests
python -m gx10_lab matrix --requests 24

# One load level, including a deliberate failure-path demo every fifth request
python -m gx10_lab load --concurrency 8 --requests 20 --invalid-every 5

# Validate the public synthetic inventory and a planning budget
python -m gx10_lab inventory --file fixtures/nodes.json
python -m gx10_lab budget --node demo-node --memory-gb 128 --vllm-gb 80 --reserve-gb 16

# Run a FastAPI service locally
python -m gx10_lab service --kind orchestrator --port 8080
```

Open `http://127.0.0.1:8080/docs` for the local FastAPI contract, then use `GET /health` or `POST /v1/run`. The containerized equivalent is:

```bash
docker compose up --build
```

This starts generic local mock STT, mock LLM, and orchestrator services. Their ports are development defaults, not a depiction of any private environment.

## Architecture

```mermaid
flowchart LR
    I[Synthetic request ID] --> O[Request orchestrator]
    O --> S[Mock STT service]
    S --> L[Mock structured-JSON service]
    L --> V[JSON validation]
    O --> H[Load harness]
    N[Public node inventory] --> B[Memory-budget validator]
    H --> R[Simulated benchmark card]
```

The Docker services and the in-process demo share the same mock service contracts. The default path never requests model weights, makes a remote call, or accepts private audio.

## Documentation

- [Architecture and request flow](docs/ARCHITECTURE.md)
- [Provenance](docs/PROVENANCE.md)
- [Limitations](docs/LIMITATIONS.md)
- [Historical context and reproduction boundary](docs/historical-observations.md)
- [vLLM configuration and comparison method](docs/CONFIGURATION_AND_COMPARISONS.md)
- [Security policy](SECURITY.md)

## Development

```bash
python -m unittest discover -s tests -v
python -m gx10_lab demo --output /tmp/gx10-demo.json
python -m gx10_lab benchmark-card --output /tmp/gx10-benchmark-card.md
```

The test suite covers normal orchestration, FastAPI health and request handling, malformed input, fault-injected invalid JSON, inventory/budget validation, the full concurrency matrix, and non-networking adapter boundaries.

MIT licensed. See [LICENSE](LICENSE).
