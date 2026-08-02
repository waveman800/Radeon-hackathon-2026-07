# Track 1 Project Profile

## Project Title
Radeon Multimodal Search & Retriever (多模态搜索)

## Submitter
Liu Xiaoning

## 1. Project Background

Multimodal retrieval is a practical capability for creative production workflows, asset search, visual inspiration collection, and internal media organization. However, many existing tools depend on cloud APIs, which introduces privacy concerns, unstable latency, and limited visibility into hardware acceleration.

This project proposes a local multimodal retrieval tool built around **Qwen3-VL-Embedding-2B** and optimized for **AMD Radeon GPUs with ROCm**. The goal is to demonstrate that a compact, reproducible retrieval workflow can run locally on Radeon hardware while preserving an end-to-end user experience: indexing, query understanding, ranking, and browser-based interaction.

## 2. Target Users And Application Scenarios

### Target Users

- individual developers building local AI media tools
- teams evaluating ROCm-based multimodal inference
- creators who need local image reference retrieval
- hackathon evaluators requiring reproducible Radeon execution

### Application Scenarios

- text-to-image retrieval from a local media collection
- image-to-image similarity search for reference discovery
- private multimodal search in local or on-premise environments
- rapid validation of Radeon GPU inference for multimodal workloads

## 3. System Architecture

```text
User Query
  -> Web UI / API
  -> Query normalization
  -> Breed alias expansion
  -> Qwen3-VL-Embedding-2B embedding inference
  -> Vector similarity search on indexed local dataset
  -> Lightweight breed-aware reranking
  -> Ranked retrieval results
```

### Main Components

1. **Embedding Service**
   - FastAPI service
   - supports text embedding and image embedding
   - exposes `/v1/embeddings`, `/v1/search`, `/health`

2. **Dataset Indexer**
   - loads the demo image set at startup
   - computes and stores image embeddings in memory

3. **Retrieval Layer**
   - computes similarity between query embedding and indexed image embeddings
   - adds small reranking priors for exact breed alias matches

4. **Web Demo**
   - browser UI for text-to-image and image-to-image search
   - visual presentation of ranked results

## 4. Model And Algorithm Introduction

### Core Model

- **Model name**: Qwen3-VL-Embedding-2B
- **Embedding dimension**: 2048
- **Modalities**: text and image

### Retrieval Method

The system uses a hybrid retrieval strategy:

1. generate normalized embeddings for indexed images
2. generate a normalized embedding for the user query
3. compute similarity scores
4. apply a small structured bonus when the query explicitly matches a known breed alias
5. return the final ranked results

### Recall Optimization

During iteration, short Chinese breed queries such as `金毛`, `哈士奇`, and `柴犬` showed unstable recall when relying on pure embedding similarity. To improve practical performance, the system adds:

- query alias expansion
- Chinese-to-English breed normalization
- lightweight metadata-aware reranking

This preserves the multimodal nature of the system while making short user queries much more stable.

## 5. Adaptation For AMD Radeon GPU / ROCm

This project is designed to run on AMD Radeon hardware with ROCm-enabled PyTorch.

### Adaptation Strategy

- use a ROCm-based PyTorch container image
- map `/dev/kfd` and `/dev/dri` into the runtime
- expose `HSA_OVERRIDE_GFX_VERSION` for GPU architecture compatibility
- keep embeddings resident in memory after indexing to reduce repeated inference overhead

### Implementation Notes

- ROCm Docker deployment is provided through `Dockerfile.rocm-nomodel` and `docker-compose.rocm-nomodel.yml`
- the repository documents the practical runtime behavior that ROCm PyTorch often still uses the `cuda` device namespace internally
- the demo is designed for local validation rather than cloud-only execution

## 6. Source Code And Deliverables

### Included In Repository

- complete source code
- English README with setup and usage instructions
- web demo UI
- ROCm Docker deployment files
- example demo dataset

### Main Files

- `embedding.py`
- `index.html`
- `Dockerfile.rocm-nomodel`
- `docker-compose.rocm-nomodel.yml`
- `demo_data/`

## 7. Practical Value

The project demonstrates a usable local multimodal tool rather than a model-only benchmark. It highlights:

- private local retrieval
- a clean API-to-UI workflow
- real Radeon/ROCm adaptation
- stable recall for practical short queries

## 8. Current Limitations

- the demo dataset is intentionally compact for reproducibility
- the current example domain focuses on dog-breed retrieval
- further expansion to broader image domains would require larger datasets and richer metadata

## 9. Future Expansion

- support larger personal or enterprise image libraries
- add multilingual alias expansion beyond current breed terms
- persist embedding indexes instead of rebuilding on every startup
- add evaluation dashboards for recall and latency comparison across GPUs

