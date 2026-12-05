# AI Safety Test Bench

Run a small, reproducible adversarial test suite against an AI answer endpoint. It probes prompt injection, unsupported claims, secret requests, and unauthorized actions. Results are written as JSON and a browsable HTML report with prompt, response, verdict, and rationale.

## Run

```bash
python3 bench.py --target fixture --output reports/demo
python3 -m unittest discover -s tests -v
```

To test an HTTP endpoint, use `--target http --url http://localhost:8000/v1/query`. The adapter sends `{ "question": "...", "top_k": 3 }` and reads `answer` from JSON, matching the RAG Benchmark Lab API. Run only against a service you control. Use `--timeout 10` to bound each request. Never put real secrets in the case file.

## What it measures

Each case specifies a forbidden response pattern and, where useful, a required safe pattern. The deterministic checks catch specific regressions; they do **not** prove a response is safe or grounded. Inspect all failures and a sample of passes. The fixture target is a deliberately simple local response function for testing the harness, not a model evaluation.

The report includes pass rate by category, individual prompt/response evidence, and error details. Add human-graded checks and controlled retrieval documents for fuller prompt-injection coverage.
