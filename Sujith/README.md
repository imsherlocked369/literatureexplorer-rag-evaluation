# LiteratureExplorer RAG Evaluation 

## Overview

This repository contains scripts and saved data for an independent black-box evaluation of the LiteratureExplorer research-paper RAG API. The evaluation covers retrieval, generated answers, automated Ragas scoring, endpoint response timing, invalid input handling, and out-of-scope queries.

The evaluation set contains 32 scored questions (`S2-001` to `S2-032`), comprising eight each of factual, explanatory, comparison, and complex questions, plus four separate out-of-scope probes (`S2-OOS-001` to `S2-OOS-004`). Reference answers and source links are recorded in the question CSV.


## Directory structure

```text
Sujith/
├── README.md
├── requirements.txt
├── .gitignore
└── scripts/
    ├── .env                             # private local credentials; never commit
    ├── collect_questions.py
    ├── build_eval_records.py
    ├── evaluate_batch.py
    ├── summarize_results.py
    ├── test_error_handling.py
    ├── test_missing_messages.py
    ├── test_set/
    │   ├── question_candidates.csv      # 32 scored questions and 4 probes
    │   └── eval_records.json            # Ragas input: scored questions only
    ├── raw_responses/
    │   └── batch/                      # 72 saved context and chat JSON responses
    └── results/
        ├── batch_ragas_scores.csv
        ├── batch_ragas_scores.json
        ├── batch_ragas_failures.json
        ├── offline_summary.txt
        ├── error_handling_tests.json
        └── error_handling_missing_messages.json
```

## Requirements and configuration

Run all commands below in **Windows Anaconda Prompt** from inside `Sujith/scripts/`. Paths in the workflow and output-file list are relative to this directory.

```cmd
conda activate suro
python -m pip install -r ..\requirements.txt
```

Configure a private local `Sujith/scripts/.env` file with valid, authorized credentials and model configuration for the LiteratureExplorer API and the Lehmus AI judge. The configuration variables used by the scripts are `RAG_BASE_URL`, `RAG_API_KEY`, `LEHMUS_BASE_URL`, `LEHMUS_API_KEY`, `LEHMUS_JUDGE_MODEL`, `LEHMUS_EMBED_MODEL`, and `LEHMUS_JUDGE_MAX_TOKENS`. Access to the university network/VPN may be required for Lehmus.

The scripts load credentials from the local `.env` file. Never commit or submit `.env` or actual API credentials; `.env` is excluded by `Sujith/.gitignore`.

## Reproducing the workflow

The existing saved outputs allow results to be inspected **without making new API requests**. Run the relevant commands below only when reproducing the experiment.

### 1. Preview and collect answers

```cmd
python collect_questions.py --limit 32
python collect_questions.py --limit 32 --run
```

Without `--run`, collection is a dry run. With `--run`, the script calls `/v1/context` and `/v1/chat/completions` for approved questions, then saves raw JSON under `raw_responses/batch/`. Successfully cached responses are reused.

### 2. Build evaluation records

```cmd
python build_eval_records.py
```

This creates `test_set/eval_records.json` containing questions, reference answers, model responses, retrieved context, source metadata, and recorded API latencies.

### 3. Score the saved answers with Ragas

```cmd
python evaluate_batch.py --limit 2
python evaluate_batch.py --limit 32
```

The evaluation uses four metrics: Context Precision, Context Recall, Answer Relevancy, and Faithfulness. Its input is the saved evaluation records; scoring requests go to the configured Lehmus models, not to LiteratureExplorer. Successful scores are cached in `results/`; missing scores should not be interpreted as zero.

### 4. Summarize saved results

```cmd
python summarize_results.py
type results\offline_summary.txt
```

The summary reads saved scores and cached endpoint metadata. It does not estimate population-wide performance or simulate load testing.

### 5. Out-of-scope probes

```cmd
python collect_questions.py --include-probes --limit 36
python collect_questions.py --include-probes --limit 36 --run
```

The four `S2-OOS-*` probes test responses to questions outside the scientific-paper knowledge base. Review their saved chat responses separately; **do not include them in the 32-question Ragas averages**.

### 6. Invalid-input checks

```cmd
python test_error_handling.py
python test_missing_messages.py
```

These tests cover empty or missing retrieval queries, malformed JSON, and missing chat messages. Their logs are saved in `results/`. The scripts avoid overwriting existing result files; do not delete logs just to rerun tests.

## Output files

- `test_set/question_candidates.csv`: question IDs, types, queries, references, source links, and review status.
- `test_set/eval_records.json`: prepared Ragas inputs for the 32 scored cases.
- `raw_responses/batch/`: cached API responses for both routes, including the separate probes.
- `results/batch_ragas_scores.csv` and `.json`: per-question metrics.
- `results/batch_ragas_failures.json`: judge error/audit log.
- `results/offline_summary.txt`: aggregated measurements from saved outputs.
- `results/error_handling_tests.json` and `error_handling_missing_messages.json`: invalid-request checks.

