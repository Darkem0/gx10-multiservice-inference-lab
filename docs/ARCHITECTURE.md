# Architecture

~~~
synthetic workload -> load harness -> routing target -> mock STT / mock LLM
                         |                  |
                         +-> metrics         +-> health endpoint

inventory -> budget model -> admission decision
~~~

The harness is deterministic so tests can assert metric shape and concurrency coverage. It does not represent a live server benchmark. A real deployment should separate gateway, worker, telemetry, secret storage, and observability concerns.
