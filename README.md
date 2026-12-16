# LLM Intent & Difficulty Router

Routes each user prompt to the cheapest LLM that can handle it. A fine-tuned DistilBERT classifies the prompt; a state machine and a weighted score pick the model.

```
prompt ─▶ ID→EN translation ─▶ DistilBERT (5 heads) ─▶ routing state machine ─▶ model
          (opus-mt, CTranslate2)                       (confidence, multi-intent,
                                                         weighted model score)
```

## What the model predicts

One shared DistilBERT backbone (`distilbert-base-uncased`), five heads:

| Head | Output |
| :--- | :--- |
| Topic | 10 classes: CODING, DATA, MATH, BUSINESS, LEGAL, CREATIVE, DOCUMENT, EDUCATION, HEALTH, GENERAL |
| Sub-topic | multi-label, valid per topic (e.g. CODING → FE, BE, DATABASE, DEVOPS…) |
| Skill required | 8 capabilities: NONE, WEB_SEARCH, VISION, IMAGE_GENERATION, CODE_EXECUTION, DOCUMENT_PARSE, RAG, API_CALL |
| Difficulty | continuous score 0–100 |
| Mode | instant · reasoning · agentic |

Indonesian prompts are translated to English first (Helsinki-NLP opus-mt-id-en via CTranslate2), so the English backbone handles both languages.

## How a model is chosen

- **Confidence gate:** top-1 confidence below 0.70 → `UNCERTAIN` (general model or ask the user to clarify).
- **Multi-intent:** top-1 and top-2 within 15% → `MULTI_INTENT` (coordinator model).
- **Otherwise** every eligible model is scored:
  `0.35 × cost + 0.30 × task affinity + 0.20 × difficulty headroom + 0.15 × mode fit`
- **Fallback:** a timeout (> 3 s) is retried once, then drops one cost tier; if every tier is down the router returns `FALLBACK_ERROR` (503).

Each decision returns its reasoning (scores of the top candidates), so routing is explainable.

## Measured results

CPU, batch size 1, 100 test prompts (model v15):

| Metric | Result |
| :--- | :--- |
| Average latency | 20.85 ms |
| p50 / p95 latency | 20.58 ms / 23.12 ms |
| Throughput | ~48 prompts/s |

INT8 dynamic quantisation: model 517 MB → 393 MB, latency 27.67 ms → 15.05 ms (1.8× faster). Predictions can shift slightly after quantisation, so the INT8 model must pass the regression suite before use.

Accuracy targets (not yet published as results): intent ≥ 90%, difficulty ≥ 85%, and ≥ 80% on `data/adversarial_test_set.json`, 1,010 hard prompts the model never sees in training. Run `training/evaluate.py` and `training/evaluate_adversarial.py` to measure them.

## Data

~5,000 synthetic training prompts (`data/dataset.json`), generated per domain by `training/generators/`, split 50% Indonesian and 50% English.

## Run it

```bash
pip install -r requirements.txt
python run_router.py                 # interactive CLI
docker compose up                    # REST (:8002 fp32, :8003 int8) and gRPC (:50052, :50053) on ONNX
cd gateway && npm install && npm run dev   # TypeScript gateway + web UI over gRPC
```

Model weights are stored with Git LFS (`git lfs pull`).

## Layout

```
common/      predictor, routing engine, post-rules
rest/ grpc/  FastAPI and gRPC servers (ONNX fp32 / int8)
gateway/     TypeScript gateway and web UI
training/    dataset generators, training, evaluation
benchmark/   load-test runner and report generator
scripts/     ONNX export and optimisation
```

Full requirements and design: [PRD.md](PRD.md).
