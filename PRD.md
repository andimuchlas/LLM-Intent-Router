# Product Requirement Document (PRD)
## Project: Intelligent LLM Intent & Difficulty Router

---

## 1. Executive Summary & Background
### 1.1 Background
In building conversational AI systems or LLM-based applications, routing queries to the most cost-effective and task-appropriate model is crucial. For instance, coding queries require high-reasoning models (e.g., Claude 3.5 Sonnet / GPT-4o), while simple greetings or factual Q&As can be handled by lightweight, cheaper models (e.g., Llama 3 8B / Gemini Flash). 

This project implements an **Intelligent Intent & Difficulty Router** utilizing a fine-tuned DistilBERT backbone. It acts as an orchestrator layer that intercepts incoming user queries and routes them dynamically based on **Intent** and **Difficulty**.

### 1.2 Core Problem Solved
1. **High Latency & API Cost**: Directing all queries to frontier models increases operating expenses and latency.
2. **Boundary Confusion**: Differentiating between similar tasks (e.g., `WEB_SEARCH` vs. `RESEARCH`, or `IMAGE` generation vs. `CREATIVE` description) is challenging for simple keyword-based routers.
3. **Ambiguous or Complex User Inputs**: Users often input vague queries or request multiple things simultaneously (e.g., "draw a diagram and write a Go script").

---

## 2. Product Objectives & Success Metrics
### 2.1 Objectives
* Deliver a lightweight (sub-1GB) routing model that classifies incoming queries into distinct intent categories and difficulty levels.
* Implement robust routing heuristics to fallback gracefully on low-confidence (UNCERTAIN) or multi-intent (MULTI_INTENT) inputs.
* Ensure low inference latency overhead (< 50ms on GPU, < 150ms on CPU).

### 2.2 Key Performance Indicators (KPIs)
* **Accuracy**:
  * Validation Intent Accuracy: $\ge 90\%$
  * Validation Difficulty Accuracy: $\ge 85\%$
  * Regression/Adversarial Test Suite Accuracy: $\ge 80\%$
* **Latency**: Average inference time per query $\le 100\text{ms}$ on CPU.
* **Fallback Rate**: Maximum 15% of production queries routed to `UNCERTAIN` under normal operational data.
* **Storage Footprint**: Total model size in production $\le 500\text{MB}$.

---

## 3. User Roles & Stakeholders
* **End-User**: Receives faster, highly accurate responses from the conversational AI system.
* **System Integrator / Backend Developer**: Integrates the Router CLI/API into the core system orchestrator.
* **ML Engineer**: Maintains, trains, and monitors the router model performance over time.

---

## 4. Functional Requirements

### 4.1 Orthogonal Multi-Task Classification
The core ML engine must classify a text prompt simultaneously across orthogonal dimensions using a shared transformer backbone:

#### A. Head 1 — TOPIC (10 classes)
1. **`CODING`**: Semua aktivitas software engineering & rekayasa sistem.
2. **`DATA`**: Data science, machine learning, analytics, dan rekayasa data.
3. **`MATH`**: Matematika murni, fisika, kimia, dan sains formal lainnya.
4. **`BUSINESS`**: Strategi bisnis, keuangan, pemasaran, SDM, dan operasional.
5. **`LEGAL`**: Hukum, kontrak, kepatuhan regulasi, dan kekayaan intelektual.
6. **`CREATIVE`**: Penulisan kreatif, konten media, copywriting, dan narasi.
7. **`DOCUMENT`**: Pemrosesan, summarisasi, ekstraksi, dan drafting dokumen formal.
8. **`EDUCATION`**: Pengajaran, pembelajaran, pembuatan konten edukatif, dan tutoring.
9. **`HEALTH`**: Kesehatan, medis, gaya hidup sehat, dan wellness (non-diagnosis).
10. **`GENERAL`**: Percakapan umum, fakta, saran personal, karir, dan chitchat.

#### B. Head 2 — SUB_TOPIC (Multi-label Array)
- **`CODING`**: `FE`, `BE`, `DATABASE`, `DEVOPS`, `ARCH`, `SECURITY`, `MOBILE`, `EMBEDDED`, `GAME_DEV`, `TEST`, `SCRIPTS`, `REVIEW`
- **`DATA`**: `ML_MODELING`, `MLOPS`, `DATA_ENGINEERING`, `STATISTICS`, `VISUALIZATION`, `DATA_CLEANING`, `FEATURE_ENG`
- **`MATH`**: `ALGEBRA_CALCULUS`, `DISCRETE_MATH`, `PROBABILITY`, `FORMULA_PROOF`, `SCIENTIFIC_THEORY`
- **`BUSINESS`**: `STRATEGY`, `FINANCE`, `MARKETING`, `SALES`, `HR`, `PRODUCT_MGMT`, `OPERATIONS`, `CUSTOMER_SUPPORT`, `STARTUP`
- **`LEGAL`**: `CONTRACT_DRAFT`, `CONTRACT_REVIEW`, `COMPLIANCE`, `IP`, `LABOR_LAW`
- **`CREATIVE`**: `STORY_SCRIPT`, `POETRY`, `BLOG_ARTICLE`, `COPYWRITING`, `SOCIAL_MEDIA`, `PROFESSIONAL_EMAIL`, `GAME_NARRATIVE`
- **`DOCUMENT`**: `SUMMARIZE`, `EXTRACT`, `DRAFT_FORMAL`, `REVIEW_DOC`, `FORMATTING`, `TRANSCRIPTION`, `TRANSLATION`
- **`EDUCATION`**: `EXPLAIN_CONCEPT`, `QUIZ_GENERATE`, `CURRICULUM`, `TUTORING`, `FLASHCARD`
- **`HEALTH`**: `MEDICAL_INFO`, `NUTRITION`, `MENTAL_HEALTH`, `FITNESS`, `MEDICATION`
- **`GENERAL`**: `CHITCHAT`, `FACT_LOOKUP`, `ADVICE`, `CAREER`, `RESEARCH_GENERAL`, `NEWS_CURRENT`

#### C. Head 3 — SKILL REQ (8 capabilities)
1. **`NONE`**: Pure LLM reasoning with no external tools.
2. **`WEB_SEARCH`**: Web searching for real-time information.
3. **`VISION`**: Visual analysis of image inputs.
4. **`IMAGE_GENERATION`**: Image generation outputs.
5. **`CODE_EXECUTION`**: Sandbox code running capabilities.
6. **`DOCUMENT_PARSE`**: Parsing files (PDF, DOCX, etc.).
7. **`RAG`**: Retrieving data from knowledge bases.
8. **`API_CALL`**: Querying external APIs or services.

#### D. Head 4 — DIFFICULTY (Continuous 0-100)
- Predicts a continuous scalar value representing the difficulty score from `0` (extremely trivial) to `100` (complex research/expert reasoning).

#### E. Head 5 — MODE SELECTION (3 classes)
1. **`instant`**: Single call direct response.
2. **`reasoning`**: Single call requiring Chain-of-Thought reasoning or single tool step.
3. **`agentic`**: Fully autonomous multi-tool, multi-step execution.

#### Valid Combination Matrix
```python
VALID_SUBTOPICS = {
    "CODING":    ["FE", "BE", "DATABASE", "DEVOPS", "ARCH", "SECURITY", "MOBILE", "EMBEDDED", "GAME_DEV", "TEST", "SCRIPTS", "REVIEW"],
    "DATA":      ["ML_MODELING", "MLOPS", "DATA_ENGINEERING", "STATISTICS", "VISUALIZATION", "DATA_CLEANING", "FEATURE_ENG"],
    "MATH":      ["ALGEBRA_CALCULUS", "DISCRETE_MATH", "PROBABILITY", "FORMULA_PROOF", "SCIENTIFIC_THEORY"],
    "BUSINESS":  ["STRATEGY", "FINANCE", "MARKETING", "SALES", "HR", "PRODUCT_MGMT", "OPERATIONS", "CUSTOMER_SUPPORT", "STARTUP"],
    "LEGAL":     ["CONTRACT_DRAFT", "CONTRACT_REVIEW", "COMPLIANCE", "IP", "LABOR_LAW"],
    "CREATIVE":  ["STORY_SCRIPT", "POETRY", "BLOG_ARTICLE", "COPYWRITING", "SOCIAL_MEDIA", "PROFESSIONAL_EMAIL", "GAME_NARRATIVE"],
    "DOCUMENT":  ["SUMMARIZE", "EXTRACT", "DRAFT_FORMAL", "REVIEW_DOC", "FORMATTING", "TRANSCRIPTION", "TRANSLATION"],
    "EDUCATION": ["EXPLAIN_CONCEPT", "QUIZ_GENERATE", "CURRICULUM", "TUTORING", "FLASHCARD"],
    "HEALTH":    ["MEDICAL_INFO", "NUTRITION", "MENTAL_HEALTH", "FITNESS", "MEDICATION"],
    "GENERAL":   ["CHITCHAT", "FACT_LOOKUP", "ADVICE", "CAREER", "RESEARCH_GENERAL", "NEWS_CURRENT"]
}
```

#### Raw Classifier Output Schema
Each generated sample in the dataset/classifier output must conform to:
```json
{
  "schema_version": "2.0",
  "prompt": "bantu fix kode SQL saya yang error pas join",
  "topic": "CODING",
  "sub_topic": ["DATABASE"],
  "skill_req": ["NONE"],
  "difficulty": 65.0,
  "mode_selection": "reasoning"
}
```

#### Final Routing Output Schema & Example
The orchestrator wrapper / CLI routing output contains both classification results and final routing decisions:
```json
{
  "schema_version": "2.0",
  "query": "hitung 12 persen dari 1500 dong",
  "topic": "MATH",
  "sub_topic": ["ALGEBRA_CALCULUS"],
  "skill_req": ["NONE"],
  "difficulty": 35.0,
  "mode_selection": "reasoning",
  "confidence": 0.9920,
  "routing_strategy": "MODEL_DIRECT",
  "routed_model": "glm-5",
  "routed_model_cost": 0.30,
  "required_capabilities": [],
  "selection_reasoning": "Query difficulty = 35.0, topic = MATH, mode_selection = reasoning\nEligible models count = 12\nDetailed Scores breakdown for Top 5 candidates:\n  1. glm-5 (Total Score: 0.8750)\n     * Cost score   : 0.8500\n     * Affinity     : 0.9000\n     * Headroom     : 0.8000\n     * Execution fit: 1.0000"
}
```

### 4.2 State Machine Routing Logic
Instead of relying purely on the raw argmax of classification outputs, the system must execute the following state machine:

```
                  [ Input Prompt ]
                         │
                         ▼
                [ Extract Logits ]
             (Intent & Difficulty heads)
                         │
        ┌────────────────┴────────────────┐
        ▼ (Confidence < 0.70)             ▼ (Confidence >= 0.70)
 [ Post-Rules / Uncertain Rescue ]   [ Check Multi-Intent Gap ]
        │                            (Top-1 > 0.50, Top-2 > 0.30, Gap < 0.15)
        │                                         │
        │                        ┌────────────────┼────────────────┐
        ▼                        ▼ (Yes)          ▼ (No)           ▼ (Low Confidence)
[ Route: UNCERTAIN ]    [ Route: MULTI_INTENT ] [ Route: MODEL_DIRECT ] [ Route: UNCERTAIN ]
```

1. **`MODEL_DIRECT`**: High-confidence classification. Direct routing to specific models.
2. **`MULTI_INTENT`**: Triggered when the top two intents are highly competitive (e.g., gap between Top-1 and Top-2 is $< 15\%$). Routes to a coordinator model capable of orchestrating sub-tasks.
   * **Multi-Intent Resolution**: For `MULTI_INTENT` route, $\text{difficulty} = \max(\text{top-1 difficulty}, \text{top-2 difficulty})$, and $\text{mode} = \max\_severity(\text{top-1 mode}, \text{top-2 mode})$ where priority order is `agentic` > `reasoning` > `instant`.
3. **`UNCERTAIN`**: Triggered when the Top-1 confidence falls below 70%. Falls back to a general-purpose model or asks for user clarification via post-rules.
   * **Confidence Threshold Justification**: The 0.70 threshold is an initial estimate. It must be tuned via ROC curve analysis on the validation set targeting an FPR < 5% for the uncertain bucket.
4. **Fallback & Circuit Breaker**: If downstream routed models timeout (> 3s), the orchestrator must retry once. If it still fails, it falls back to a model with `cost_tier - 1`. If all tiers are down, it returns routing strategy `FALLBACK_ERROR` with a 503 response.

#### 4.2.1 Multi-label & Multi-skill Activation Limitations (v15/v16 Analysis)
During edge-case sanity testing, complex inputs containing compound requests (e.g. combining database design and REST API programming, or file reading and web search) often fallback to single-label classifications.
* **Root Cause**: The classification pipeline applies sigmoid thresholds ($\ge 0.5$ for sub-topic, $\ge 0.4$ for skill requirements). When a prompt lacks strong representation in the training dataset, secondary class probabilities fail to exceed these thresholds, causing the router to default to the single highest-probability class (`argmax`).
* **Mitigation Guidelines**:
  1. *Dynamic Thresholding*: Optimize thresholds dynamically based on the confidence gap between the top classification heads.
  2. *Balanced Fine-Tuning*: Enrich the training pipeline dataset generators (e.g., `generators/coding.py`) with mixed compound samples containing explicit multiple sub-topic tags and multiple skill requirements.

### 4.3 Model Selection & Soft Scoring
To choose the most optimal candidate among eligible models, the router evaluates them using a weighted scoring formula:
$$\text{Total Score} = 0.35 \times \text{Cost Score} + 0.30 \times \text{Task Affinity} + 0.20 \times \text{Difficulty Headroom} + 0.15 \times \text{Execution Mode Fit}$$

* **Cost Score (35%)**: Minimize cost. Dynamically calculated based on the candidate's cost index normalized against all eligible models (lower cost yields higher score):
  $$\text{Cost Score} = 1 - \frac{\text{cost}_i - \text{cost}_{\min}}{\text{cost}_{\max} - \text{cost}_{\min}}$$
  * *Guard*: If $\text{cost}_{\max} == \text{cost}_{\min}$, then $\text{Cost Score} = 1.0$.
* **Task Affinity (30%)**: Maximize task-specific alignment. Derived from a pre-configured affinity matrix for the predicted Task or Sub-task.
* **Difficulty Headroom (20%)**: Sweet spot calculation. Clamped to range `[0.0, 1.0]`:
  $$\text{Headroom Score} = \max\left(0.0, \min\left(1.0, 1 - \max\left(0, \frac{\text{difficulty} - \text{model\_ceiling}}{20}\right) \times 2 - \max\left(0, \frac{\text{model\_floor} - \text{difficulty}}{30}\right)\right)\right)$$
* **Execution Mode Fit (15%)**: Evaluates whether the predicted execution mode (e.g., `DIRECT`, `REASONING`) is optimally supported by the candidate model.

### 4.4 CLI and API Interfaces
* **Interactive CLI**: Developer mode allowing real-time prompt testing with color-coded classification outputs, confidence scores, and applied routing strategies.
* **Batch Evaluator**: An automated utility script to evaluate model versions against test sets and log performance metrics (confusion matrix, precision, recall, F1-score).

### 4.5 Interactive Interpretability Visualizer Suite
The system must provide developer-facing visualization interfaces to debug model decisions:
* **Saliency Map Visualizer**: Displays word-by-word token contributions to intent predictions, allowing developers to inspect model focus.
* **3D Vector Space Visualizer (`/vector.html`)**:
  - **PCA Projection**: Backend extracts the `[CLS]` token embedding (768 dimensions) from the DistilBERT model, reduces it to 3 components ($x, y, z$) via a pre-fitted PCA model over the training dataset, and exposes it through the `/api/analyze` endpoint.
  - **Interactive 3D Scatter Plot**: Rendered using Plotly.js to cluster the dataset coordinates by task.
  - **Nearest Neighbors Analysis**: Displays the top 5 closest training prompts for the queried input, validating the model's semantic clustering logic.
  - **Shared Navigation Bar**: A premium, responsive glassmorphism header navigation bar allowing seamless transition between the Saliency Map and the 3D Vector Space interfaces.

### 4.6 Dataset Generation & Multi-Language Pipeline
To ensure robust performance across multiple languages:
* **Automated Translation Pipeline (`translator.py`)**: Uses a dictionary-based mapping module (sorted by length descending to prevent substring collisions) to automatically translate spatial/domain-specific terms across 12 file generators.
* **Balanced Dataset Distribution**: Generates a total of ~7,500 training samples with a 50% Indonesian and 50% English distribution to stabilize the model's confidence scores on English queries.
* **Adversarial English Verification**: Includes hard-negative English cases in the adversarial test suite to test boundary performance.

---

## 5. Non-Functional Requirements
### 5.1 Performance & Latency
* **Model Backbone**: `distilbert-base-uncased` to optimize accuracy for English queries and reduce the storage/RAM footprint.
* **GPU Inference**: Under 30ms batch size 1.
* **CPU Inference**: Under 100ms batch size 1.

#### 5.1.1 Actual Benchmark Results (v15 Model)
The following benchmark results were recorded on a CPU environment using a dataset of 100 test prompts via [benchmark_performance.py](file:///home/andi/work/Router/scratch/benchmark_performance.py):

| Metric | Target / Requirement | Actual Result (CPU) | Status |
| :--- | :--- | :--- | :---: |
| **Net Model RAM Footprint** | $\le 500\text{MB}$ storage footprint target | **1.06 GB** | ⚠️ Exceeds 500MB target |
| **Peak Process CPU RAM** | - | **1.79 GB** | - |
| **Average Latency** | $\le 100\text{ms}$ on CPU | **20.85 ms** | 🟢 Passed |
| **Median Latency (p50)** | - | **20.58 ms** | 🟢 Passed |
| **95th Percentile (p95)** | - | **23.12 ms** | 🟢 Passed |
| **Prompt Throughput** | - | **47.97 prompts/sec** | - |
| **Token Throughput** | - | **1026.01 tokens/sec** | - |

#### 5.1.2 Dynamic Quantization Optimization (INT8)
Applying Post-Training Dynamic 8-bit Quantization (`torch.quantization.quantize_dynamic`) yields the following results on CPU:

* **Storage Footprint**: Disk size reduced from **517.34 MB** to **393.38 MB** (~24.0% reduction), successfully meeting the **$\le 500\text{MB}$** production target.
* **Inference Speed**: Average latency dropped from **27.67 ms** to **15.05 ms** (a **1.8x speedup** on CPU).
* **RAM Footprint**: Active process RAM memory footprint for the quantized model is **1.16 GB** (due to system allocator behavior/overhead during dynamic quantization testing). When starting from a clean process, the expected runtime memory usage is significantly lower.
* **Accuracy Trade-off**: Minor prediction variations may occur (e.g., 1 out of 5 prompts mismatched in class argmax during testing), which requires regression testing validation before production deployment.

### 5.2 Storage & Cleanliness
* **Cleanup Policies**: All training runs must automatically prune optimizer states (`optimizer.pt`, `scheduler.pt`, `rng_state.pth`) and unnecessary intermediate checkpoints to keep workspace disk size below 1GB (down from raw 30GB).

### 5.3 Reliability & Safety
* **Adversarial Safety**: Model changes must be verified against `adversarial_test_set.json`—a separate dataset containing hard-negative edge cases that the model has never seen during training or validation phases.

---

## 6. Development & Verification Plan
### 6.1 Testing Suite
* **Unit Tests**: Verifying the state machine behavior under simulated probability logits.
* **Regression Tests**: Testing performance differences between baseline models and the multi-task model on the `adversarial_test_set.json`.
* **Accuracy Threshold Check**: Deployments will block if accuracy on the regression suite drops below $80\%$.

## 7. Model Routing Matrix
Below is a reference snippet showing the top 5 models from the supported LLM stats database. The routing engine dynamically selects from the full list of 146 models configured in `model_metadata.py`.

| Model | Country | License | Context | Input $/M | Output $/M | Speed | Stats Score | Code Arena | Reasoning | Math | Coding | Search | Writing | Vision | Tools | Long Ctx | Finance | Legal | Health | GPQA | AIME 2025 | SWE-bench Verified | ARC-AGI v2 | MMMLU | MMMU | BrowseComp | CharXiv-R | MMMU-Pro | ScreenSpot Pro | MCP Atlas | HLE | SimpleQA | OSWorld | Toolathlon | Terminal Bench | TAU2 Retail | FrontierMath | MRCR v2 | SciCode | Apex Agents | SWE-bench Pro | Parameters (B) | Latency | Knowledge Cutoff | Multimodal | Released | Organization |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Claude Opus 4.6 | 🇺🇸 | Closed | 1M | $5.00 | $25.00 | 20c/s | 2.132 | 58.0 | 52.8 | 42.9 | 36.7 | 45.5 | 35.3 | 34.1 | 34.4 | 32.0 | 29.6 | 13.8 | 91.3% | 99.8% | 80.8% | 68.8% | 91.1% | — | 84.0% | 77.4% | 77.3% | — | 62.7% | 53.1% | — | 72.7% | — | — | — | — | 76.0% | — | — | — | - | 2.9s | - | Feb. 2026 | Anthropic | — | — |
| GPT-5.5 | 🇺🇸 | Closed | 1.1M | $5.00 | $30.00 | 40c/s | 2.118 | 60.7 | 48.4 | 50.3 | 36.0 | 31.8 | 44.8 | 39.2 | 26.9 | 28.4 | – | – | 93.6% | — | — | 85.0% | — | — | 84.4% | — | 83.2% | — | 75.3% | 52.2% | — | — | 55.6% | — | — | 35.4% | 74.0% | — | — | 58.6% | - | 14.2s | Dec. 2025 | Apr. 2026 | OpenAI | — | — |
| Gemini 3.1 Pro | 🇺🇸 | Closed | 1.0M | $2.50 | $15.00 | 127c/s | 2.102 | 58.0 | 55.5 | 42.7 | 37.4 | – | 40.5 | 32.9 | 15.1 | 3.9 | 3.9 | 28.9 | 94.3% | — | 80.6% | 77.1% | 92.6% | — | 85.9% | — | 80.5% | — | 69.2% | 51.4% | — | — | — | — | — | — | 26.3% | 59.0% | 33.5% | 54.2% | - | 6.0s | Jan. 2025 | Feb. 2026 | Google | — | — |
| Claude Opus 4.7 | 🇺🇸 | Closed | 1M | $5.00 | $25.00 | 35c/s | 1.923 | 57.7 | 52.4 | 48.5 | 30.1 | – | 43.4 | 37.7 | 17.0 | 36.5 | – | 36.8 | 94.2% | — | 87.6% | — | 91.5% | — | 79.3% | 91.0% | — | — | 77.3% | 54.7% | — | — | — | — | — | — | — | — | — | 64.3% | - | 1.1s | - | Apr. 2026 | Anthropic | — | — |
| Claude Fable 5 | 🇺🇸 | Closed | 1M | $10.00 | $50.00 | 42c/s | 1.853 | 70.5 | 56.1 | 56.6 | – | – | 50.0 | – | – | 36.4 | 38.1 | 32.3 | — | — | 95.0% | — | — | — | — | — | — | — | — | 64.5% | — | — | — | — | — | — | — | — | — | 80.0% | - | 16.9s | - | Jun. 2026 | Anthropic | — | — |

## 8. Indonesian Input Translation Subsystem
To maintain high performance on English-trained classification models while supporting Indonesian user queries, the system integrates a local translation layer.

### 8.1 Evaluated Candidate Models
To select the optimal translation module, three local neural machine translation options are integrated and benchmarked:
1. **`Helsinki-NLP/opus-mt-id-en`**: MarianMT architecture hosted via Hugging Face Transformers. Highly accessible but utilizes PyTorch/HF pipeline wrappers.
2. **`MarianNMT (pymarian)`**: Native C++-backed MarianNMT engine. Provides highly optimized inference speeds suitable for high-throughput environments.
3. **`Argos Translate`**: An open-source, fully offline translation library powered by OpenNMT. Runs on C++ Translate engine (CTranslate2) with Stanza sentence detection.

### 8.2 Evaluation Metrics
Candidates are compared across the following criteria to choose the production default:
* **Model Size (MB)**: Total storage required for weights/packages.
* **Latency (ms)**: Average time to translate batch size 1 prompts (target $\le 100$ms).
* **Memory Utilization (MB)**: RAM footprint under concurrent workloads.
* **Translation Quality (BLEU/Semantic Alignment)**: Quality validation on standard benchmark samples.

---

## 9. Future Roadmap & Next Steps

### 9.1 Agentic Dataset Generation & Validation Pipeline
Currently, the training dataset is generated programmatically using template strings and randomized word lists (e.g. in [coding.py](file:///home/andi/work/Router/generators/coding.py)). To improve prompt diversity, natural flow, and model performance, the next development phase consists of building an automated **Agentic AI Pipeline**:

1. **Generator Agent**: An autonomous agent tasked with generating realistic, diverse, and grammatically natural user prompts, including complex multi-skill and multi-sub-topic edge cases.
2. **Dual-Judge Evaluators**: Two independent LLM judge agents to evaluate the quality of the generated dataset:
   * **Judge A (Class & Quality Checker)**: Evaluates semantic alignment, verifies classifications (Topic, Sub-topic, Skill), and checks grammar/naturalness.
   * **Judge B (Complexity & Safety Auditor)**: Calibrates the continuous difficulty rating ($0-100$), aligns mode selections (`instant`, `reasoning`, `agentic`), and audits for data duplicates or leakage.
   * *Consensus Mechanism*: A generated prompt is only committed to the master dataset if approved by both judges.

