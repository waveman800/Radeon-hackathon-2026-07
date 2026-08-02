# Radeon Multimodal Retriever

English submission-ready repository for **Track 1** of the AMD Radeon Hackathon.

This project turns **Qwen3-VL-Embedding-2B** into a local multimodal retrieval tool running on **AMD Radeon GPU + ROCm**. It provides:

- an embedding API compatible with text and image inputs
- a lightweight web demo for **text-to-image** and **image-to-image** retrieval
- a ROCm-oriented deployment path for local execution on Radeon hardware

Current submitter name: **Liu Xiaoning**

## 1. Project Overview

### Background
Many multimodal applications rely on cloud APIs, which limits privacy, increases latency, and makes GPU optimization hard to verify locally. This project focuses on a practical local workflow: deploy a multimodal embedding service on AMD Radeon GPU, then expose it as an image retrieval tool with a simple browser UI.

### Target Users

- developers building local multimodal search tools
- teams evaluating ROCm for private visual retrieval workloads
- creators who need lightweight local image reference search
- hackathon evaluators who need a reproducible Radeon demo

### Main Use Cases

- search a local image gallery with natural language
- retrieve visually similar images from an example image
- validate ROCm inference performance on a small but complete end-to-end workflow

## 2. What The System Does

The system indexes a local dog-breed image dataset and supports two retrieval modes:

1. **Text-to-image retrieval**
   Example: query `golden retriever`, `哈士奇`, or `柴犬`
2. **Image-to-image retrieval**
   Upload a reference image and retrieve similar images from the indexed dataset

To improve recall for short breed queries, the service uses a hybrid strategy:

- Qwen3-VL embedding similarity as the main retrieval signal
- query expansion for breed aliases
- lightweight breed-aware reranking for exact or near-exact breed mentions

## 3. System Architecture

```text
Browser UI
  -> /v1/search
     -> query normalization and breed alias expansion
     -> Qwen3-VL-Embedding-2B inference
     -> vector similarity against indexed demo dataset
     -> light reranking with breed prior
     -> ranked image results

Image dataset
  -> startup indexing
  -> embedding cache in memory
```

Key files:

- [embedding.py](file:///workspace/persistent/dev/embedding_api/embedding.py): main FastAPI service and retrieval logic
- [index.html](file:///workspace/persistent/dev/embedding_api/index.html): browser demo
- [docker-compose.rocm-nomodel.yml](file:///workspace/persistent/dev/embedding_api/docker-compose.rocm-nomodel.yml): ROCm deployment entry
- [Dockerfile.rocm-nomodel](file:///workspace/persistent/dev/embedding_api/Dockerfile.rocm-nomodel): ROCm container image
- [demo_data](file:///workspace/persistent/dev/embedding_api/demo_data): demo dataset

## 4. Model And Algorithm

### Base Model

- **Model**: `Qwen3-VL-Embedding-2B`
- **Embedding dimension**: `2048`
- **Modalities**: text and image

### Retrieval Pipeline

1. Build embeddings for all demo images at startup
2. Convert a text or image query into an embedding
3. Compute cosine-like similarity using normalized vectors
4. Apply small breed-aware boosts when the query explicitly matches known breed aliases
5. Return ranked results

### Practical Recall Improvement

For short breed queries such as `金毛`, `哈士奇`, and `柴犬`, direct embedding similarity alone may be unstable. This repository adds:

- alias mapping such as `金毛 -> golden retriever`
- expanded query text before embedding
- a small reranking bonus for matched breed names

This improves the ranking stability without replacing the multimodal model itself.

## 5. AMD Radeon / ROCm Adaptation

This project is designed for **AMD Radeon GPU inference**.

### ROCm Notes

- the container base image uses `rocm/pytorch`
- Radeon devices are mapped with `/dev/kfd` and `/dev/dri`
- `HSA_OVERRIDE_GFX_VERSION` can be configured in `.env`
- although the environment is ROCm, PyTorch/Transformers often still use the `cuda` device namespace internally when running ROCm wheels

### Optimization Choices

- preload and index the demo dataset at startup
- keep embeddings in memory for low-latency retrieval
- use normalized vectors for stable scoring
- avoid extra model calls during reranking

## 6. Repository Structure

```text
embedding_api/
├── embedding.py
├── index.html
├── demo_search.py
├── demo_data/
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
├── .env.example
├── requirements.txt
└── download-model.py
```

## 7. Environment Setup

### Requirements

- Linux with Docker
- AMD Radeon GPU with ROCm support
- model files available under `models/Qwen3-VL-Embedding-2B`

### Python Dependencies

See [requirements.txt](file:///workspace/persistent/dev/embedding_api/requirements.txt).

Additional runtime packages used in the container:

- `modelscope`
- `transformers`
- `accelerate`
- `pillow`
- `python-dotenv`

## 8. Quick Start

### Option A: Run With Python

1. Copy the environment file:

```bash
cp .env.example .env
```

2. Update `.env` if needed.

3. Start the service:

```bash
python embedding.py
```

4. Open the demo:

```text
http://localhost:6008
```

### Option B: Run With Docker Compose On ROCm

1. Prepare the environment file:

```bash
cp .env.example .env
```

2. Make sure the model path is mounted correctly.

3. Start the ROCm stack:

```bash
docker compose -f docker-compose.rocm-nomodel.yml up -d --build
```

4. Check health:

```bash
curl http://localhost:6008/health
```

## 9. API Usage

### Health Check

```bash
curl http://localhost:6008/health
```

### Text Embedding

```bash
curl -X POST http://localhost:6008/v1/embeddings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{"input": "golden retriever", "model": "Qwen3-VL-Embedding-2B"}'
```

### Text-to-Image Search

```bash
curl -X POST http://localhost:6008/v1/search \
  -H "Content-Type: application/json" \
  -d '{"input": "金毛", "top_k": 5}'
```

## 10. Reproducibility Instructions

Evaluators can reproduce the submitted results with the following steps:

1. Clone the repository
2. Prepare the model directory under `models/`
3. Copy `.env.example` to `.env`
4. Start the service with Python or Docker Compose
5. Open `http://localhost:6008`
6. Test the following queries:
   - `金毛`
   - `哈士奇`
   - `柴犬`
7. Verify that the matching breed appears at the top of the result list

## 11. Demo Scope

This repository currently focuses on a compact, reproducible demo:

- supported demo categories: dog breeds
- supported retrieval modes: text-to-image and image-to-image
- supported deployment target: local ROCm-based Radeon environment

## 12. Submission Checklist

For Track 1 submission, this repository now covers:

- source code repository
- English README with environment setup, dependencies, and startup guide
- reproducible local demo entry

Still to be prepared manually outside this repository:

- project profile PDF export
- demo video
- supplementary PPT or poster export

