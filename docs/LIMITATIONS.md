# Limitations

- The default STT and LLM services are deterministic mocks. They do not run a model, allocate GPU/unified memory, or contact an endpoint.
- Load latency, p50/p95, throughput, JSON validity, failure rate, and memory figures are simulated workload values. They are not benchmarks or capacity guarantees.
- The memory guard is planning arithmetic, not a scheduler, telemetry collector, or admission controller for a live runtime.
- Optional Faster-Whisper and vLLM integrations need separate licensing, model-rights, security, observability, and performance review.
- The service has intentionally minimal local-development security. Do not expose it directly to untrusted networks or send sensitive content to it.
