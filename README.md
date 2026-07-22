# GX10 Multiservice Inference Lab

A clean-room, eight-node-capable laboratory for evaluating generic speech-to-text (STT) and large-language-model (LLM) service patterns. It is intentionally mock-first: the included services, workload, telemetry, and fixtures run without GPUs, model weights, credentials, or private data.

The project is an engineering reference, not a production deployment or a benchmark. Any real hardware result must be reproduced with a disclosed workload, model, and configuration before publication.

## What is included

- Generic node inventory and unified-memory budget checks.
- Dockerized mock STT and LLM HTTP services.
- A deterministic load matrix for 1, 2, 4, 8, 12, and 16 concurrent requests.
- Metrics for p50/p95 latency, throughput, JSON validity, timeout/failure rate, and estimated memory use.
- Optional adapter boundaries for Faster-Whisper and OpenAI-compatible vLLM.
- A comparison-methodology interface for Atlas Inference, SGLang, TensorRT-LLM, TGI, llama.cpp, and Transformers serving.

## Quick start

~~~bash
python -m gx10_lab demo
python -m gx10_lab health --inventory fixtures/nodes.json
python -m gx10_lab load --concurrency 12
python -m unittest discover -s tests -v
~~~

Docker mock services:

~~~bash
docker compose up --build
~~~

## Scope and safety

- Fixtures are synthetic and deterministic.
- The repository does not contain model weights, private traffic, topology, prompts, or credentials.
- The mock metrics are illustrative only and are clearly marked as simulated.
- Review [historical observations](docs/historical-observations.md) separately from reproducible measurements.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [vLLM configuration and comparison method](docs/CONFIGURATION_AND_COMPARISONS.md)
- [Provenance](docs/PROVENANCE.md)
- [Limitations](docs/LIMITATIONS.md)
- [Security](SECURITY.md)

## License

MIT. See [LICENSE](LICENSE).
