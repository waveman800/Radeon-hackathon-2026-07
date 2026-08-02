# Supplementary Material: Poster Outline

## Project
Radeon Multimodal Search & Retriever (多模态搜索)

## Submitter
Liu Xiaoning

## One-line Summary
A local multimodal image retrieval tool powered by Qwen3-VL-Embedding-2B and accelerated on AMD Radeon GPU with ROCm.

## Problem

- cloud-based multimodal tools are hard to validate locally
- private visual retrieval needs low-latency local deployment
- short natural-language queries are often unstable in pure embedding ranking

## Solution

- local embedding service with FastAPI
- browser-based text-to-image and image-to-image demo
- ROCm-oriented deployment path for AMD Radeon GPUs
- hybrid retrieval with alias expansion and lightweight reranking

## User Value

- private local search
- practical browser demo instead of model-only output
- reproducible Radeon GPU workflow
- better recall for short real-world queries

## Technical Highlights

- Qwen3-VL-Embedding-2B for text and image embeddings
- in-memory image indexing for fast retrieval
- English and Chinese breed-query support
- ROCm Docker environment for local Radeon inference

## Demo Flow

1. start the ROCm service
2. open the local web page
3. enter a text query such as `金毛` or upload a dog image
4. receive ranked search results in real time

## AMD Radeon / ROCm Value

- runs locally on Radeon hardware
- shows real inference and retrieval workflow
- demonstrates practical adaptation instead of synthetic benchmark only

## Suggested Poster Sections

- Background
- User Scenario
- Architecture
- ROCm Adaptation
- Demo Screenshots
- Retrieval Before/After Optimization
- Practical Value

