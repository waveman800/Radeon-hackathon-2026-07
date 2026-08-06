# Radeon Multimodal Search & Retriever (多模态搜索)

This is the submission project for **Track 1: Development of Multimodal Content Creation Tools** of the **AMD Radeon Hackathon 2026-07**.

本项目是 **AMD Radeon Hackathon 2026-07 赛道 1：多模态内容创作工具的开发** 参赛作品。

Current Submitter: **Liu Xiaoning / 刘晓宁**

---

## Track 1 Submission Checklist / 赛道 1 提交清单

This repository is organized to match the four submission categories required by Track 1.

本仓库按赛道要求的四类材料组织。

1. **Project Profile Document (PDF) 项目简介文档（PDF）**
   - See [`submission/track1_project_profile.md`](submission/track1_project_profile.md) for project background, target users & scenarios, system architecture, model & algorithm introduction, and AMD Radeon GPU / ROCm adaptation description.
   - 项目背景、目标用户与应用场景、系统架构、模型与算法介绍、AMD Radeon 显卡 / ROCm 适配说明详见 [`submission/track1_project_profile.md`](submission/track1_project_profile.md)。

2. **Project Source Code 项目源代码**
   - Complete source code repository / 完整的源代码仓库：本仓库全部代码。
   - README file including environment configuration, startup guide and dependency list / 包含环境配置、启动指南和依赖列表的 README 文件：即本文档。

3. **Demo Video 演示视频**
   - Recommended duration: 3–5 minutes / 推荐时长：3–5 分钟。
   - Demonstrate the actual operation process / 演示实际操作流程。
   - Show actual execution performance on an AMD Radeon GPU, from command line / GUI to final results (clarity, stability and diversity of outputs) / 在 AMD Radeon 显卡上的实际执行性能，从命令行 / 图形界面到最终结果（输出内容的清晰度、稳定性与多样性）。
   - Demo video is submitted separately via the hackathon platform / 演示视频通过大赛平台另行提交。

4. **Supplementary Materials (Choose One) 补充材料（三选一）**
   - Poster / PPT scripts highlighting creative scenarios and practical value / 突出创意应用场景与工具实用价值的海报 / PPT 脚本：
     - [`submission/track1_poster_outline.md`](submission/track1_poster_outline.md)
     - [`submission/track1_demo_ppt_bilingual.md`](submission/track1_demo_ppt_bilingual.md)
     - [`submission/track1_pr_intro_en.md`](submission/track1_pr_intro_en.md)

---

## 1. Project Introduction

### Context / 项目背景

Many multimodal applications rely on cloud APIs, which introduces privacy risks, unstable latency, and challenges in verifying the local GPU acceleration process. This project focuses on a practical local workflow: deploying multimodal vector services on AMD Radeon GPUs and providing image retrieval capabilities through a simple browser interface.

许多多模态应用依赖云端 API，带来隐私风险、不稳定延迟，并且难以验证本地 GPU 加速过程。本项目聚焦一个实用的本地工作流：在 AMD Radeon GPU 上部署多模态向量服务，并通过简洁的浏览器界面提供图像检索能力。

### Target Users / 目标用户

- Developers building local multimodal search tools
- Teams evaluating ROCm-based visual retrieval solutions
- Creators needing lightweight local image reference retrieval
- Evaluators needing to reproduce Radeon demonstration workflows

### Main Use Cases / 应用场景

- Searching local image libraries using natural language
- Retrieving visually similar images through reference pictures
- Verifying ROCm inference capabilities in a complete but lightweight end-to-end process

- 使用自然语言搜索本地图库
- 通过参考图片检索视觉相似的图像
- 在完整但轻量的端到端流程中验证 ROCm 推理能力

## 2. System Features / 系统特性

The system indexes a local dog breed example dataset at startup and supports two retrieval methods / 系统在启动时为本地狗狗品种示例数据集建立索引，并支持两种检索方式：

1.  **Text-to-Image Search / 文搜图**
    Example inputs / 示例输入: `golden retriever`, `哈士奇`, or `柴犬`
2.  **Image-to-Image Search / 图搜图**
    Upload a reference image to retrieve similar images from the local indexed dataset / 上传参考图片，从本地已索引数据集中检索相似图像

To improve recall for short text breed queries, the service adopts a hybrid retrieval strategy / 为提升短文本品种查询的召回效果，服务采用混合检索策略：

- Qwen3-VL embedding similarity as the primary signal / Qwen3-VL 嵌入相似度作为主要信号
- Query expansion for breed aliases / 品种别名查询扩展
- Lightweight reranking for exact or approximate breed name matches / 针对完全或近似匹配品种名称的轻量重排序

## 3. System Architecture / 系统架构

```text
Browser Interface / 浏览器界面
  -> /v1/search
     -> Query normalization and breed alias expansion / 查询归一化与品种别名扩展
     -> Qwen3-VL-Embedding-2B inference / 模型推理
     -> Vector similarity calculation with indexed dataset / 与已索引数据集计算向量相似度
     -> Lightweight breed-prior reranking / 轻量品种优先重排序
     -> Return ranked image results / 返回排序后的图像结果

Image Dataset / 图像数据集
  -> Indexed at startup / 启动时建立索引
  -> Vectors cached in memory / 向量缓存于内存
```

Key Files / 关键文件：

- [embedding.py](embedding.py): FastAPI main service and retrieval logic / FastAPI 主服务与检索逻辑
- [index.html](index.html): Browser demo page / 浏览器演示页面
- [docker-compose.rocm-nomodel.yml](docker-compose.rocm-nomodel.yml): ROCm deployment entry / ROCm 部署入口
- [Dockerfile.rocm-nomodel](Dockerfile.rocm-nomodel): ROCm container image definition / ROCm 容器镜像定义
- [demo_data](demo_data): Demo dataset / 演示数据集

## 4. Model and Algorithm / 模型与算法

### Base Model / 基础模型

- **Model Name / 模型名称**: `Qwen3-VL-Embedding-2B`
- **Vector Dimension / 向量维度**: `2048`
- **Supported Modalities / 支持模态**: Text, Image / 文本、图像

### Retrieval Process / 检索流程

1. Build vector index for all demo images at startup / 启动时为所有演示图像构建向量索引
2. Convert text or image queries into vectors / 将文本或图像查询转换为向量
3. Calculate cosine similarity using normalized vectors / 使用归一化向量计算余弦相似度
4. Add lightweight breed weighting when a query explicitly matches known breed aliases / 当查询明确匹配已知品种别名时增加轻量品种权重
5. Return ranked results / 返回排序结果

### Recall Optimization / 召回优化

For short text queries like `Golden Retriever`, `Husky`, or `Shiba Inu`, relying solely on vector similarity can be unstable. To improve performance, this project adds:

- Alias mapping, e.g., `金毛 -> golden retriever`
- Query expansion before vectorization
- Lightweight reranking bonus for matching breed names

This improves ranking stability without changing the underlying multimodal model.

## 5. AMD Radeon / ROCm Adaptation / AMD Radeon 显卡 / ROCm 适配说明

This project is designed for **AMD Radeon GPU inference** / 本项目面向 **AMD Radeon GPU 推理** 设计。

### ROCm Notes / ROCm 说明

- Container base image uses `rocm/pytorch` / 容器基础镜像使用 `rocm/pytorch`
- Radeon devices are mapped via `/dev/kfd` and `/dev/dri` / Radeon 设备通过 `/dev/kfd` 与 `/dev/dri` 映射
- Compatibility configuration via `HSA_OVERRIDE_GFX_VERSION` in `.env` / 通过 `.env` 中的 `HSA_OVERRIDE_GFX_VERSION` 配置兼容性
- Although the actual environment is ROCm, PyTorch/Transformers usually still use `cuda` as the device namespace under ROCm wheels / 虽然实际环境为 ROCm，但在 ROCm 版本的 PyTorch/Transformers 中通常仍使用 `cuda` 作为设备命名空间

### Optimization Choices / 优化策略

- Preload model and index demo data at startup / 启动时预加载模型并建立演示数据索引
- Keep image vectors in memory to reduce retrieval latency / 图像向量驻留内存以降低检索延迟
- Use normalized vectors to improve scoring stability / 使用归一化向量提升评分稳定性
- Avoid extra model inference calls during the reranking phase / 重排序阶段避免额外的模型推理调用

## 6. Repository Structure / 仓库结构

```text
embedding_api/
├── embedding.py                 # FastAPI main service and retrieval logic / 主服务与检索逻辑
├── index.html                   # Browser demo page / 浏览器演示页面
├── demo_search.py               # Command-line search demo / 命令行搜索演示
├── demo_data/                   # Demo dataset / 演示数据集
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
├── .env.example                 # Environment configuration template / 环境变量配置模板
├── requirements.txt             # Python dependencies / Python 依赖列表
├── download-model.py            # Model download helper / 模型下载辅助脚本
└── submission/                  # Track 1 submission documents / 赛道 1 提交材料
    ├── track1_project_profile.md
    ├── track1_poster_outline.md
    ├── track1_demo_ppt_bilingual.md
    ├── track1_pr_intro_en.md
    └── track1_submission_checklist.md
```

## 7. Preparation / 环境配置

### Basic Requirements / 基本要求

- Linux environment / Linux 环境
- Docker (if using containerized startup) / Docker（若使用容器化启动）
- AMD Radeon GPU supporting ROCm / 支持 ROCm 的 AMD Radeon GPU
- Prepared model directory at `models/Qwen3-VL-Embedding-2B` or actual path / 已准备好的模型目录 `models/Qwen3-VL-Embedding-2B` 或实际路径

### Python Dependencies / Python 依赖

Please refer to [requirements.txt](requirements.txt).

Container runtime also uses / 容器运行还使用：

- `modelscope`
- `transformers`
- `accelerate`
- `pillow`
- `python-dotenv`

## 8. Quick Start / 启动指南

### Method 1: Run directly with Python / 方式 1：直接以 Python 运行

1. Copy environment file / 复制环境文件：
   ```bash
   cp .env.example .env
   ```
2. Modify `.env` as needed / 按需修改 `.env`
3. Start the service / 启动服务：
   ```bash
   python embedding.py
   ```
4. Open demo page / 打开演示页面：
   ```text
   http://localhost:6008
   ```

### Method 2: Run with Docker Compose in ROCm environment / 方式 2：在 ROCm 环境下使用 Docker Compose 运行

1. Prepare environment file / 准备环境文件：
   ```bash
   cp .env.example .env
   ```
2. Confirm model path mounting / 确认模型路径挂载
3. Start ROCm service / 启动 ROCm 服务：
   ```bash
   docker compose -f docker-compose.rocm-nomodel.yml up -d --build
   ```
4. Check health status / 检查健康状态：
   ```bash
   curl http://localhost:6008/health
   ```

## 9. API Usage Examples / API 使用示例

### Health Check / 健康检查
```bash
curl http://localhost:6008/health
```

### Text Embedding Interface / 文本嵌入接口
```bash
curl -X POST http://localhost:6008/v1/embeddings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{"input": "golden retriever", "model": "Qwen3-VL-Embedding-2B"}'
```

### Text-to-Image Search Interface / 文搜图接口
```bash
curl -X POST http://localhost:6008/v1/search \
  -H "Content-Type: application/json" \
  -d '{"input": "golden retriever", "top_k": 5}'
```

## 10. Reproduction Guide / 复现指南

Evaluators can follow these steps to reproduce the project results / 评审者可按以下步骤复现项目结果：

1. Clone the repository / 克隆仓库
2. Prepare model directory under `models/` / 在 `models/` 下准备模型目录
3. Copy `.env.example` to `.env` / 复制 `.env.example` 为 `.env`
4. Start the service using Python or Docker Compose / 使用 Python 或 Docker Compose 启动服务
5. Open `http://localhost:6008` / 打开 `http://localhost:6008`
6. Test the following queries / 测试以下查询：
   - `Golden Retriever`
   - `Husky`
   - `Shiba Inu`
7. Observe if the corresponding breeds consistently appear at the top positions / 观察对应品种是否稳定出现在结果前列

## 11. Demo Scope / 演示范围

The current repository focuses on a compact, reproducible demo version / 当前仓库聚焦于一个精简、可复现的演示版本：

- Supported demo categories: Dog breeds / 支持的演示类别：狗狗品种
- Supported retrieval modes: Text-to-Image, Image-to-Image / 支持的检索模式：文搜图、图搜图
- Supported deployment target: Local ROCm Radeon environment / 支持的部署目标：本地 ROCm Radeon 环境
