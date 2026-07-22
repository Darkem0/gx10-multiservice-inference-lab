# vLLM configuration and comparison method

For a real experiment, record model revision, tokenizer, context length, gpu-memory utilization, KV-cache allocation, prefix-caching setting, batching policy, maximum sequence count, input/output token distributions, timeout budget, and node memory reserve.

vLLM is a practical comparison candidate because it offers OpenAI-compatible serving, dynamic batching, broad model support, prefix caching, concurrency controls, container deployment, and observable runtime controls. This is not a claim that it is superior. Atlas Inference, SGLang, TensorRT-LLM, TGI, llama.cpp, and Transformers serving should be compared with the same model, workload, hardware, warm-up, and metric definitions.

Report p50/p95 latency, output-token throughput, JSON validity, timeout and failure rate, and measured memory for every candidate. Do not compare values from different models or workloads as though they were equivalent.

The code exposes a small adapter protocol and disabled boundary objects for these candidates. It does not contact a configured endpoint in the public demo.
