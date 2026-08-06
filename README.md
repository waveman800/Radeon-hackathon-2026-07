# Radeon Multimodal Search & Retriever

This is the submission project for **Track 1: Development of Multimodal Content Creation Tools** of the **AMD Radeon Hackathon 2026-07**.

Current Submitter: **Liu Xiaoning**

---

## Track 1 Submission Checklist

This repository is organized to match the four submission categories required by Track 1.

1. **Project Profile Document (PDF)**
   - See [`submission/track1_project_profile.md`](submission/track1_project_profile.md) for project background, target users & scenarios, system architecture, model & algorithm introduction, and AMD Radeon GPU / ROCm adaptation description.

2. **Project Source Code**
   - Complete source code repository: the entire codebase in this repository.
   - README file including environment configuration, startup guide and dependency list: this document.

3. **Demo Video**
   - Recommended duration: 3–5 minutes.
   - Demonstrate the actual operation process.
   - Show actual execution performance on an AMD Radeon GPU, from command line / GUI to final results (clarity, stability and diversity of outputs).
   - Demo video is submitted separately via the hackathon platform.

4. **Supplementary Materials (Choose One)**
   - Poster / PPT scripts highlighting creative scenarios and practical value:
     - [`submission/track1_poster_outline.md`](submission/track1_poster_outline.md)
     - [`submission/track1_demo_ppt_bilingual.md`](submission/track1_demo_ppt_bilingual.md)
     - [`submission/track1_pr_intro_en.md`](submission/track1_pr_intro_en.md)

---

## 1. Project Introduction

### Context

Many multimodal applications rely on cloud APIs, which introduces privacy risks, unstable latency, and challenges in verifying the local GPU acceleration process. This project focuses on a practical local workflow: deploying multimodal vector services on AMD Radeon GPUs and providing image retrieval capabilities through a simple browser interface.

### Target Users

- Developers building local multimodal search tools.
- Teams evaluating ROCm-based visual retrieval solutions.
- Creators needing lightweight local image reference retrieval.
- Evaluators needing to reproduce Radeon demonstration workflows.

### Main Use Cases

- Searching local image libraries using natural language.
- Retrieving visually similar images through reference pictures.
- Verifying ROCm inference capabilities in a complete but lightweight end-to-end process.

---

## 2. System Features

The system indexes a local dog breed example dataset at startup and supports two retrieval methods:

1. **Text-to-Image Search**
   - Example inputs: `golden retriever`, `husky`, or `shiba inu`.
2. **Image-to-Image Search**
   - Upload a reference image to retrieve similar images from the local indexed dataset.

To improve recall for short text breed queries, the service adopts a hybrid retrieval strategy:

- Qwen3-VL embedding similarity as the primary signal.
- Query expansion for breed aliases.
- Lightweight reranking for exact or approximate breed name matches.

---

## 3. System Architecture

```text
Browser Interface
  -> /v1/search
     -> Query normalization and breed alias expansion
     -> Qwen3-VL-Embedding-2B inference
     -> Vector similarity calculation with indexed dataset
     -> Lightweight breed-prior reranking
     -> Return ranked image results

Image Dataset
  -> Indexed at startup
  -> Vectors cached in memory
```

Key Files:

- [`embedding.py`](embedding.py): FastAPI main service and retrieval logic.
- [`index.html`](index.html): Browser demo page.
- [`docker-compose.rocm-nomodel.yml`](docker-compose.rocm-nomodel.yml): ROCm deployment entry.
- [`Dockerfile.rocm-nomodel`](Dockerfile.rocm-nomodel): ROCm container image definition.
- [`demo_data`](demo_data): Demo dataset.

---

## 4. Model and Algorithm

### Base Model

- **Model Name**: `Qwen3-VL-Embedding-2B`
- **Vector Dimension**: `2048`
- **Supported Modalities**: Text, Image

### Retrieval Process

1. Build vector index for all demo images at startup.
2. Convert text or image queries into vectors.
3. Calculate cosine similarity using normalized vectors.
4. Add lightweight breed weighting when a query explicitly matches known breed aliases.
5. Return ranked results.

### Recall Optimization

For short text queries like `Golden Retriever`, `Husky`, or `Shiba Inu`, relying solely on vector similarity can be unstable. To improve performance, this project adds:

- Alias mapping, e.g., `golden -> golden retriever`.
- Query expansion before vectorization.
- Lightweight reranking bonus for matching breed names.

This improves ranking stability without changing the underlying multimodal model.

---

## 5. AMD Radeon / ROCm Adaptation

This project is designed for **AMD Radeon GPU inference**.

### ROCm Notes

- Container base image uses `rocm/pytorch`.
- Radeon devices are mapped via `/dev/kfd` and `/dev/dri`.
- Compatibility configuration via `HSA_OVERRIDE_GFX_VERSION` in `.env`.
- Although the actual environment is ROCm, PyTorch/Transformers usually still use `cuda` as the device namespace under ROCm wheels.

### Optimization Choices

- Preload model and index demo data at startup.
- Keep image vectors in memory to reduce retrieval latency.
- Use normalized vectors to improve scoring stability.
- Avoid extra model inference calls during the reranking phase.

---

## 6. Repository Structure

```text
embedding_api/
├── embedding.py                 # FastAPI main service and retrieval logic
├── index.html                   # Browser demo page
├── demo_search.py               # Command-line search demo
├── demo_data/                   # Demo dataset
│   └── dogs/
│       ├── corgi/
│       ├── french_bulldog/
│       ├── german_shepherd/
│       ├── golden_retriever/
│       ├── husky/
│       └── shiba_inu/
├── Dockerfile.rocm-nomodel
├── docker-compose.rocm-nomodel.yml
├── Dockerfile.cuda-runtime-nomodel
├── docker-compose.cuda-nomodel.yml
├── Dockerfile.cpu-nomodel
├── docker-compose.cpu-nomodel.yml
├── .env.example                 # Environment configuration template
├── requirements.txt             # Python dependencies
├── download-model.py            # Model download helper
└── submission/                  # Track 1 submission documents
    ├── track1_project_profile.md
    ├── track1_poster_outline.md
    ├── track1_demo_ppt_bilingual.md
    ├── track1_pr_intro_en.md
    └── track1_submission_checklist.md
```

---

## 7. Preparation

### Basic Requirements

- Linux environment.
- Docker (if using containerized startup).
- AMD Radeon GPU supporting ROCm.
- Prepared model directory at `models/Qwen3-VL-Embedding-2B` or the actual path configured in `.env`.

### Python Dependencies

Please refer to [`requirements.txt`](requirements.txt).

Container runtime also uses:

- `modelscope`
- `transformers`
- `accelerate`
- `pillow`
- `python-dotenv`

---

## 8. Quick Start

### Method 1: Run Directly with Python

1. Copy the environment file:
   ```bash
   cp .env.example .env
   ```
2. Modify `.env` as needed.
3. Start the service:
   ```bash
   python embedding.py
   ```
4. Open the demo page:
   ```text
   http://localhost:6008
   ```

### Method 2: Run with Docker Compose in a ROCm Environment

1. Prepare the environment file:
   ```bash
   cp .env.example .env
   ```
2. Confirm the model path mounting.
3. Start the ROCm service:
   ```bash
   docker compose -f docker-compose.rocm-nomodel.yml up -d --build
   ```
4. Check the health status:
   ```bash
   curl http://localhost:6008/health
   ```

---

## 9. API Usage Examples

### Health Check

```bash
curl http://localhost:6008/health
```

### Text Embedding Interface

```bash
curl -X POST http://localhost:6008/v1/embeddings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{"input": "golden retriever", "model": "Qwen3-VL-Embedding-2B"}'
```

### Text-to-Image Search Interface

```bash
curl -X POST http://localhost:6008/v1/search \
  -H "Content-Type: application/json" \
  -d '{"input": "golden retriever", "top_k": 5}'
```

---

## 10. Reproduction Guide

Evaluators can follow these steps to reproduce the project results:

1. Clone the repository.
2. Prepare the model directory under `models/`.
3. Copy `.env.example` to `.env`.
4. Start the service using Python or Docker Compose.
5. Open `http://localhost:6008`.
6. Test the following queries:
   - `Golden Retriever`
   - `Husky`
   - `Shiba Inu`
7. Observe whether the corresponding breeds consistently appear at the top positions.

---

## 11. Demo Scope

The current repository focuses on a compact, reproducible demo version:

- Supported demo categories: Dog breeds.
- Supported retrieval modes: Text-to-Image, Image-to-Image.
- Supported deployment target: Local ROCm Radeon environment.
