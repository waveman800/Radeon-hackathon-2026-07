# Radeon Multimodal Search & Retriever (多模态搜索) Demo PPT

Track 1 Demo Presentation Script  
赛道一项目演示文稿

Submitter / 提交人: **Liu Xiaoning / 刘晓宁**

---

## Slide 1. Cover / 封面

### Radeon Multimodal Search & Retriever (多模态搜索)
### 基于 AMD Radeon + ROCm 的本地多模态搜索与检索系统

- English:
  Local multimodal image retrieval demo powered by Qwen3-VL-Embedding-2B and accelerated on AMD Radeon GPU with ROCm.
- 中文:
  一个基于 Qwen3-VL-Embedding-2B、运行在 AMD Radeon + ROCm 上的本地多模态图像检索演示系统。

- English:
  Supports text-to-image retrieval and image-to-image retrieval in a lightweight web demo.
- 中文:
  支持文搜图与图搜图，并提供轻量化 Web 演示界面。

Suggested visuals / 建议配图:
- project title
- architecture thumbnail
- demo homepage screenshot

---

## Slide 2. Problem Statement / 问题背景

### Why Do We Need Local Multimodal Retrieval?
### 为什么需要本地多模态检索？

- English:
  Many multimodal tools depend on cloud APIs, which brings privacy risks, unstable latency, and limited control over hardware acceleration.
- 中文:
  许多多模态工具依赖云端 API，这会带来隐私风险、时延不稳定，以及对硬件加速过程缺乏可控性。

- English:
  It is still challenging to verify whether an AMD Radeon GPU is truly running the end-to-end retrieval pipeline.
- 中文:
  在实际应用中，如何验证 AMD Radeon 显卡是否真正参与了端到端检索流程，仍然是一个挑战。

- English:
  Pure embedding ranking can also be unstable for short natural-language queries such as dog breed names.
- 中文:
  同时，纯向量检索在处理“金毛”“哈士奇”这类短文本查询时，排序结果容易不稳定。

---

## Slide 3. Our Solution / 解决方案

### A Local ROCm-Native Demo Workflow
### 一个面向 ROCm 的本地演示工作流

- English:
  We built a local retrieval service around Qwen3-VL-Embedding-2B, FastAPI, and a browser-based demo interface.
- 中文:
  我们围绕 Qwen3-VL-Embedding-2B、FastAPI 和浏览器端界面，构建了一个本地多模态检索服务。

- English:
  The project demonstrates a full workflow: model loading, dataset indexing, query embedding, similarity retrieval, reranking, and web interaction.
- 中文:
  该项目展示了完整流程，包括模型加载、数据索引、查询向量生成、相似度检索、重排序以及 Web 交互。

- English:
  The whole pipeline is designed to run locally on AMD Radeon GPU with ROCm.
- 中文:
  整个流程设计为可在 AMD Radeon 显卡与 ROCm 环境下本地运行。

---

## Slide 4. What The System Can Do / 系统能力

### Core User Functions
### 核心功能

- English:
  Text-to-image retrieval: type a query such as "golden retriever" or "柴犬" and get ranked image results.
- 中文:
  文搜图：输入“golden retriever”或“柴犬”等文本，返回排序后的图像结果。

- English:
  Image-to-image retrieval: upload a reference image and retrieve visually similar items from the local dataset.
- 中文:
  图搜图：上传参考图片，从本地图像库中检索视觉相似结果。

- English:
  API support: the same service exposes embedding and search endpoints for future integration.
- 中文:
  API 支持：服务同时暴露 embedding 与 search 接口，便于后续系统集成。

---

## Slide 5. System Architecture / 系统架构

### End-to-End Retrieval Pipeline
### 端到端检索架构

```text
User Query / 用户输入
    -> Web UI / API
    -> Query normalization / 查询标准化
    -> Breed alias expansion / 品种别名扩展
    -> Qwen3-VL embedding inference / Qwen3-VL 向量推理
    -> Vector similarity search / 向量相似度检索
    -> Lightweight reranking / 轻量重排序
    -> Ranked image results / 排序结果输出
```

- English:
  Demo images are indexed at startup and stored in memory for low-latency retrieval.
- 中文:
  演示图片在服务启动时完成索引，并缓存于内存中，以降低检索时延。

- English:
  This architecture is compact, reproducible, and suitable for local validation on Radeon hardware.
- 中文:
  该架构紧凑、可复现，适合在 Radeon 硬件上做本地验证。

---

## Slide 6. Model And Retrieval Logic / 模型与检索逻辑

### Qwen3-VL-Embedding-2B + Hybrid Retrieval
### Qwen3-VL-Embedding-2B + 混合检索策略

- English:
  The base model is Qwen3-VL-Embedding-2B with 2048-dimensional embeddings for both text and image inputs.
- 中文:
  核心模型为 Qwen3-VL-Embedding-2B，文本与图像统一生成 2048 维向量。

- English:
  Retrieval uses normalized embeddings and similarity scoring as the main signal.
- 中文:
  检索主流程采用归一化向量与相似度打分作为主信号。

- English:
  To improve real-world ranking stability, we added alias expansion and lightweight breed-aware reranking.
- 中文:
  为提升实际检索稳定性，我们加入了别名扩展与轻量级的品种感知重排序。

---

## Slide 7. ROCm Adaptation / ROCm 适配

### Why AMD Radeon Matters Here
### 为什么这里强调 AMD Radeon

- English:
  This project is not only a model demo, but also a practical validation of local multimodal retrieval on AMD Radeon hardware.
- 中文:
  这不仅是一个模型演示，更是一个在 AMD Radeon 硬件上验证本地多模态检索能力的实践案例。

- English:
  In ROCm-enabled PyTorch, the runtime may still report the device namespace as `cuda`, which is expected behavior.
- 中文:
  在 ROCm 版本的 PyTorch 中，运行时通常仍会以 `cuda` 作为设备命名空间，这属于正常现象。

- English:
  We validated the running service through health checks and actual GPU-based model inference.
- 中文:
  我们通过健康检查接口与实际 GPU 推理过程，验证了服务确实运行在显卡路径上。

Suggested visuals / 建议配图:
- health endpoint screenshot with `"device": "cuda"`
- ROCm startup log snippet

---

## Slide 8. Demo Workflow / 演示流程

### Live Demo Steps
### 现场演示步骤

- English:
  Step 1: Start the service and open the local demo page.
- 中文:
  第一步：启动服务并打开本地演示页面。

- English:
  Step 2: Enter a text query such as "金毛" or "husky".
- 中文:
  第二步：输入“金毛”或“husky”等文本查询。

- English:
  Step 3: Show the ranked results and explain breed-aware retrieval.
- 中文:
  第三步：展示排序结果，并说明品种感知检索的作用。

- English:
  Step 4: Upload a dog image and demonstrate image-to-image retrieval.
- 中文:
  第四步：上传一张狗狗图片，展示图搜图能力。

Suggested visuals / 建议配图:
- browser demo screenshot
- text query result screenshot
- image upload result screenshot

---

## Slide 9. Retrieval Optimization / 检索优化

### From Unstable Recall To Better Ranking
### 从召回不稳到结果优化

- English:
  Early results showed ranking issues for short breed queries, especially in Chinese.
- 中文:
  在早期版本中，短文本品种查询尤其是中文查询存在排序不稳定的问题。

- English:
  The root causes included weak alias coverage and pure vector scoring without structured hints.
- 中文:
  根因主要包括别名覆盖不足，以及完全依赖纯向量打分、缺少结构化提示。

- English:
  We improved the system with query expansion, Chinese-English alias mapping, and a small breed bonus.
- 中文:
  我们通过查询扩展、中英文品种映射与小幅品种加权，对系统进行了优化。

- English:
  This made queries such as "金毛", "哈士奇", and "柴犬" more stable in practice.
- 中文:
  这使得“金毛”“哈士奇”“柴犬”等查询在实际使用中更加稳定。

---

## Slide 10. Practical Value / 实际价值

### Why This Project Is Useful
### 这个项目的实际意义

- English:
  It demonstrates a usable local AI workflow instead of a model-only benchmark.
- 中文:
  它展示的是一个可用的本地 AI 工作流，而不是单纯的模型跑分。

- English:
  It is suitable for private media search, local knowledge tools, and multimodal application prototyping.
- 中文:
  它适用于私有素材检索、本地知识工具，以及多模态应用原型验证。

- English:
  It also provides a reproducible reference for deploying multimodal retrieval on AMD Radeon hardware.
- 中文:
  同时，它为在 AMD Radeon 硬件上部署多模态检索提供了一个可复现的参考样例。

---

## Slide 11. Limitations And Next Steps / 局限性与下一步

### What We Will Improve Next
### 后续优化方向

- English:
  The current demo dataset is intentionally small and focused on dog breeds for reproducibility.
- 中文:
  当前演示数据集为了保证可复现性而保持较小规模，并聚焦于狗品种场景。

- English:
  In the future, we plan to support larger image libraries and broader semantic categories.
- 中文:
  后续我们计划支持更大的图像库，以及更丰富的语义类别。

- English:
  We also want to persist indexes, add evaluation dashboards, and improve multilingual query support.
- 中文:
  我们也希望增加索引持久化、效果评估面板，以及更强的多语言查询支持。

---

## Slide 12. Closing / 结语

### Thank You
### 谢谢观看

- English:
  Radeon Multimodal Search & Retriever shows that local multimodal retrieval can be practical, reproducible, and GPU-accelerated on AMD Radeon with ROCm.
- 中文:
  Radeon Multimodal Search & Retriever (多模态搜索) 证明了本地多模态检索不仅可以实用化，也可以在 AMD Radeon + ROCm 上实现可复现的 GPU 加速。

- English:
  We look forward to expanding this demo into a broader local multimodal search platform.
- 中文:
  我们期待将这个演示进一步扩展为更完整的本地多模态检索平台。

Contact / 联系方式:
- Git repository / 项目仓库
- Submitter: Liu Xiaoning / 刘晓宁

---

## Optional Appendix / 可选附录

### Appendix A. Key Files / 关键文件

- `embedding.py`
- `index.html`
- `docker-compose.rocm-nomodel.yml`
- `Dockerfile.rocm-nomodel`
- `submission/track1_project_profile.md`

### Appendix B. Suggested Screenshot List / 建议截图清单

- ROCm service health response
- Web homepage
- Text query: `golden retriever`
- Text query: `柴犬`
- Image upload retrieval result
- Ranked image gallery view

### Appendix C. Suggested Presentation Time / 建议演讲时长

- Slide 1-2: 30 seconds
- Slide 3-5: 60 seconds
- Slide 6-9: 90 seconds
- Slide 10-12: 45 seconds
- Live demo: 60-90 seconds
