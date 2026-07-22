# Architecture

```mermaid
flowchart TD
    C[CLI or FastAPI request] --> O[InferenceOrchestrator]
    O --> STT[MockSttService]
    STT --> T[Timestamped synthetic transcript]
    T --> LLM[MockStructuredJsonService]
    LLM --> J[JSON parse and schema validation]
    O --> R[Orchestration response]

    H[Concurrent harness] --> O
    H --> M[Simulated p50/p95, throughput, validity, failure report]
    M --> B[Generated benchmark card]

    I[Public node inventory JSON] --> V[Inventory validator]
    V --> G[Memory-budget guard]
```

## Default path

The default CLI instantiates the same `MockSttService`, `MockStructuredJsonService`, and `InferenceOrchestrator` used by the FastAPI routes. The harness creates concurrent synthetic request objects and processes them through those components. This is real application control flow, not a pre-written demo response.

To prevent accidental benchmark claims, the reported latency, throughput, and memory values are deterministic simulation values derived after processing. The response labels them as simulated mock values.

## Service boundaries

`docker compose up --build` exposes three local development services:

- `mock-stt`: health plus transcription contract;
- `mock-llm`: health plus structured JSON contract;
- `orchestrator`: combined request and load-harness contract.

They are generic public mock services. No private address, model endpoint, runtime configuration, model weight, or environment topology is embedded in the repository.

## Extension points

`gx10_lab.adapters` defines optional Faster-Whisper and OpenAI-compatible vLLM interfaces. An adapter must be configured and evaluated in the deployment environment; the public demo does not instantiate it or make a network call.
