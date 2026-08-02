# coding=utf-8
import time
import torch
import uvicorn
import os
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Request, Depends
from starlette.status import HTTP_401_UNAUTHORIZED
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import numpy as np
from PIL import Image
from io import BytesIO
import base64
from typing import Union
from transformers import AutoProcessor, AutoModel

# 加载 .env 文件（如果存在）
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局数据库
image_database = []

BREED_ALIASES = {
    "husky": ["husky", "siberian husky", "哈士奇", "二哈"],
    "corgi": ["corgi", "welsh corgi", "柯基", "柯基犬"],
    "shiba_inu": ["shiba inu", "shiba", "柴犬"],
    "golden_retriever": ["golden retriever", "retriever", "金毛", "金毛犬", "金毛寻回犬"],
    "french_bulldog": ["french bulldog", "frenchie", "法斗", "法国斗牛犬"],
    "german_shepherd": ["german shepherd", "gsd", "德牧", "德国牧羊犬"],
}


def normalize_query_text(text: str) -> str:
    return " ".join((text or "").strip().lower().split())


def get_query_matched_breeds(text: str) -> List[str]:
    normalized = normalize_query_text(text)
    matched = []
    if not normalized:
        return matched

    for breed, aliases in BREED_ALIASES.items():
        candidates = aliases + [breed, breed.replace("_", " ")]
        if any(candidate and (normalized == candidate or candidate in normalized) for candidate in candidates):
            matched.append(breed)
    return matched


def expand_query_text(text: str) -> str:
    expanded_parts = [text]
    for breed in get_query_matched_breeds(text):
        expanded_parts.extend(BREED_ALIASES.get(breed, []))
        expanded_parts.append(breed.replace("_", " "))

    # 去重并保持顺序
    unique_parts = []
    seen = set()
    for part in expanded_parts:
        key = normalize_query_text(part)
        if key and key not in seen:
            unique_parts.append(part)
            seen.add(key)
    return " ".join(unique_parts)


def compute_breed_bonus(text: Optional[str], breed: str) -> float:
    if not text:
        return 0.0

    normalized = normalize_query_text(text)
    aliases = BREED_ALIASES.get(breed, []) + [breed, breed.replace("_", " ")]

    if any(normalized == alias for alias in aliases):
        return 0.18
    if any(alias and alias in normalized for alias in aliases):
        return 0.12
    return 0.0

def index_images():
    """索引图片库"""
    global image_database
    data_dir = "demo_data"
    if not os.path.exists(data_dir):
        return
        
    print(f"Indexing images in {data_dir}...")
    for root, dirs, files in os.walk(data_dir):
        for filename in files:
            if filename.endswith((".jpg", ".jpeg", ".png")):
                path = os.path.join(root, filename)
                print(f"Indexing {path}...")
                # 相对路径用于前端展示
                rel_path = os.path.relpath(path, os.getcwd())
                
                parts = path.split(os.sep)
                if len(parts) >= 3:
                    category = parts[-3]
                    breed = parts[-2]
                else:
                    category = "unknown"
                    breed = "unknown"

                try:
                    img = Image.open(path).convert('RGB')
                    embedding = get_embedding(image=img)
                    # 归一化
                    norm_val = np.linalg.norm(embedding)
                    if norm_val > 0:
                        embedding = embedding / norm_val
                    
                    image_database.append({
                        "path": rel_path,
                        "category": category,
                        "breed": breed,
                        "embedding": embedding
                    })
                except Exception as e:
                    print(f"Failed to index {path}: {e}")
    print(f"Indexed {len(image_database)} images.")

# 挂载静态文件
app.mount("/demo_data", StaticFiles(directory="demo_data"), name="demo_data")

@app.get("/")
async def get_index():
    """提供前端页面"""
    return FileResponse("index.html")

@app.post("/v1/search")
async def search(request: Request):
    """Web 搜索接口"""
    data = await request.json()
    input_data = data.get("input")
    top_k = data.get("top_k", 6)

    text, image = None, None
    if isinstance(input_data, str):
        text = input_data
    elif isinstance(input_data, dict):
        item_type = input_data.get('type', 'text')
        if item_type == 'text':
            text = input_data.get('data')
        elif item_type == 'image':
            image = decode_base64_image(input_data.get('data'))

    expanded_text = expand_query_text(text) if text and not image else text
    
    # 获取查询向量
    query_embedding = get_embedding(text=expanded_text, image=image)
    norm_val = np.linalg.norm(query_embedding)
    if norm_val > 0:
        query_embedding = query_embedding / norm_val

    # 计算相似度
    results = []
    for item in image_database:
        raw_score = float(np.dot(query_embedding, item["embedding"]))
        breed_bonus = compute_breed_bonus(text, item["breed"])
        score = raw_score + breed_bonus
        results.append({
            "path": item["path"],
            "category": item["category"],
            "breed": item["breed"],
            "score": score,
            "raw_score": raw_score,
            "breed_bonus": breed_bonus,
        })
    
    # 排序
    results.sort(key=lambda x: x["score"], reverse=True)

    return [{k: v for k, v in item.items() if k not in {"raw_score", "breed_bonus"}} for item in results[:top_k]]



# 请求模型
class EmbeddingRequest(BaseModel):
    input: Union[str, List[str], Dict[str, Any], List[Dict[str, Any]]]
    model: str = "Qwen3-VL-Embedding-2B"


class EmbeddingResponse(BaseModel):
    data: List[Dict[str, Any]]
    model: str
    object: str
    usage: Dict[str, int]


# 全局模型变量
processor = None
model = None


def load_model():
    """加载 Qwen3-VL-Embedding-2B 模型"""
    global processor, model
    
    model_path = os.environ.get('MODEL_PATH', '/app/models/Qwen3-VL-Embedding-2B')
    device = os.environ.get('DEVICE', 'cpu')
    
    print(f"Loading Qwen3-VL-Embedding-2B from {model_path}")
    print(f"Device: {device}")
    
    # 加载处理器和模型
    processor = AutoProcessor.from_pretrained(model_path, trust_remote_code=True)
    model = AutoModel.from_pretrained(
        model_path, 
        trust_remote_code=True,
        torch_dtype=torch.float32,
        device_map=device
    )
    model.eval()
    
    print("Model loaded successfully!")
    return processor, model


def decode_base64_image(base64_str: str) -> Image.Image:
    """Decode base64 image data to PIL Image."""
    try:
        # Remove data URI prefix if present
        if base64_str.startswith('data:image'):
            base64_str = base64_str.split(',')[1]
        
        # Decode base64 string
        image_data = base64.b64decode(base64_str)
        
        # Convert to PIL Image
        return Image.open(BytesIO(image_data)).convert('RGB')
    except Exception as e:
        print(f"Failed to decode image: {str(e)}")
        raise HTTPException(status_code=400, detail="Invalid image data")


def process_input_item(item):
    """处理单个输入项，返回 (text, image) 元组"""
    text = None
    image = None
    
    if isinstance(item, str):
        # 纯文本
        text = item
    elif isinstance(item, dict):
        # 字典格式
        item_type = item.get('type', 'text')
        if item_type == 'text':
            text = item.get('data', '')
        elif item_type == 'image':
            image = decode_base64_image(item.get('data', ''))
    
    return text, image


def get_embedding(text: Optional[str] = None, image: Optional[Image.Image] = None) -> np.ndarray:
    """为文本或图像生成嵌入向量"""
    global processor, model
    
    # Qwen3-VL-Embedding 推荐的指令格式
    if image and not text:
        # 图像端（Document 端）：仅使用图像占位符，不添加额外指令
        text = "<|vision_start|><|image_pad|><|vision_end|>"
    elif text and not image:
        # 查询端（Query 端）：使用标准的检索指令前缀
        text = f"Represent the query for retrieving relevant images: {text}"

    # 准备输入
    if text and image:
        # 如果是图搜图，通常也将图像视为查询的一部分
        inputs = processor(text=[text], images=[image], return_tensors="pt", padding=True)
    elif text:
        inputs = processor(text=[text], return_tensors="pt", padding=True, truncation=True)
    else:
        raise ValueError("Must provide either text or image")
    
    # 移动到设备
    device = next(model.parameters()).device
    inputs = {k: v.to(device) if isinstance(v, torch.Tensor) else v for k, v in inputs.items()}
    
    # 生成嵌入
    with torch.no_grad():
        outputs = model(**inputs)
        
        # 提取 last_hidden_state 并进行 Masked Mean Pooling
        if hasattr(outputs, 'last_hidden_state'):
            last_hidden_state = outputs.last_hidden_state
            # 使用 attention_mask 进行加权平均，忽略 padding token
            attention_mask = inputs.get('attention_mask')
            if attention_mask is not None:
                input_mask_expanded = attention_mask.unsqueeze(-1).expand(last_hidden_state.size()).float()
                sum_embeddings = torch.sum(last_hidden_state * input_mask_expanded, 1)
                sum_mask = torch.clamp(input_mask_expanded.sum(1), min=1e-9)
                embedding = sum_embeddings / sum_mask
                embedding = embedding[0]
            else:
                embedding = last_hidden_state.mean(dim=1)[0]
        elif hasattr(outputs, 'pooler_output') and outputs.pooler_output is not None:
            embedding = outputs.pooler_output[0]
        else:
            embedding = outputs[0][0]
            
    # L2 归一化，这对余弦相似度至关重要
    embedding = torch.nn.functional.normalize(embedding.unsqueeze(0), p=2, dim=1).squeeze(0)
    
    # 转换为 numpy
    return embedding.cpu().numpy()


async def verify_token(request: Request):
    auth_header = request.headers.get('Authorization')
    api_key = os.environ.get('API_KEY', 'sk-hv6xtPbK183j3RR306Fe23B6196b4d919a8e854887F6213d')
    if auth_header:
        token_type, _, token = auth_header.partition(' ')
        if token_type.lower() == "bearer" and token == api_key:
            return True
    raise HTTPException(
        status_code=HTTP_401_UNAUTHORIZED,
        detail="Invalid authorization credentials",
    )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "model": os.environ.get('MODEL_PATH', 'unknown'),
        "device": os.environ.get('DEVICE', 'cpu'),
        "version": "1.0.0",
        "model_type": "Qwen3-VL-Embedding-2B",
        "model_loaded": model is not None
    }


@app.get("/api-info")
async def api_info():
    """API information endpoint."""
    return {
        "name": "Embedding API",
        "version": "1.0.0",
        "endpoints": {
            "embeddings": "/v1/embeddings",
            "health": "/health"
        },
        "model": "Qwen3-VL-Embedding-2B",
        "device": os.environ.get('DEVICE', 'cpu'),
        "dimension": int(os.environ.get('EMBEDDING_DIMENSION', '2048'))
    }


@app.post("/v1/embeddings")
async def get_embeddings(request: EmbeddingRequest, authorized: bool = Depends(verify_token)):
    global processor, model
    
    if processor is None or model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # 处理输入数据
        input_data = request.input
        
        # 统一转换为列表
        items = []
        if isinstance(input_data, str):
            items.append({"type": "text", "data": input_data})
        elif isinstance(input_data, dict):
            items.append(input_data)
        elif isinstance(input_data, list):
            for item in input_data:
                if isinstance(item, str):
                    items.append({"type": "text", "data": item})
                else:
                    items.append(item)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported input type: {type(input_data)}")
        
        # 生成嵌入
        embeddings = []
        total_tokens = 0
        
        for item in items:
            item_type = item.get('type', 'text')
            text = None
            image = None
            
            if item_type == 'text':
                text = item.get('data', '')
                total_tokens += len(text.split())
            elif item_type == 'image':
                image = decode_base64_image(item.get('data', ''))
                total_tokens += 256 # 图像近似 token
            
            # 生成嵌入
            embedding = get_embedding(text=text, image=image)
            embeddings.append(embedding)
        
        # 获取目标维度
        target_dimension = int(os.environ.get('EMBEDDING_DIMENSION', '2048'))
        
        # 调整维度并归一化
        processed_embeddings = []
        for embedding in embeddings:
            # 调整维度
            if len(embedding) != target_dimension:
                if len(embedding) > target_dimension:
                    embedding = embedding[:target_dimension]
                else:
                    embedding = np.pad(embedding, (0, target_dimension - len(embedding)))
            
            # L2 归一化
            norm_val = np.linalg.norm(embedding)
            if norm_val > 0:
                embedding = embedding / norm_val
            
            processed_embeddings.append(embedding.tolist())
        
        # 构建响应
        response_data = {
            "data": [
                {
                    "embedding": emb,
                    "index": idx,
                    "object": "embedding"
                } for idx, emb in enumerate(processed_embeddings)
            ],
            "model": request.model,
            "object": "list",
            "usage": {
                "prompt_tokens": total_tokens,
                "total_tokens": total_tokens
            }
        }
        
        return response_data
        
    except Exception as e:
        import traceback
        print(f"Error processing request: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    # 从环境变量获取配置
    model_path = os.environ.get('MODEL_PATH', '/app/models/Qwen3-VL-Embedding-2B')
    device = os.environ.get('DEVICE', 'cpu')
    port = int(os.environ.get('PORT', '6008'))
    embedding_dimension = int(os.environ.get('EMBEDDING_DIMENSION', '2048'))
    
    print("=" * 50)
    print("Embedding API with Qwen3-VL-Embedding-2B")
    print("=" * 50)
    print(f"模型路径: {model_path}")
    print(f"计算设备: {device}")
    print(f"服务端口: {port}")
    print(f"嵌入维度: {embedding_dimension}")
    print("=" * 50)
    
    # 加载模型
    try:
        load_model()
        index_images()
        print(f"Model and Index loaded successfully!")
        print(f"Starting server on port {port}")
    except Exception as e:
        print(f"Error loading model: {e}")
        import traceback
        traceback.print_exc()
        raise
    
    # 监听所有网络接口，允许外部访问
    host = os.environ.get('HOST', '0.0.0.0')
    uvicorn.run(app, host=host, port=port)
