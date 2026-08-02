import os
import base64
import requests
import numpy as np
from typing import List, Dict, Any

# 配置
API_URL = "http://localhost:6008/v1/embeddings"
API_KEY = "sk-hv6xtPbK183j3RR306Fe23B6196b4d919a8e854887F6213d"
DATA_DIR = "demo_data"

def get_embedding(item: Dict[str, Any]) -> List[float]:
    """调用 API 获取单个项目的嵌入向量"""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    response = requests.post(API_URL, headers=headers, json={
        "input": [item],
        "model": "Qwen3-VL-Embedding-2B"
    })
    if response.status_code == 200:
        return response.json()["data"][0]["embedding"]
    else:
        print(f"Error: {response.text}")
        return []

def encode_image(image_path: str) -> str:
    """将图片编码为 base64"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """计算余弦相似度"""
    a = np.array(v1)
    b = np.array(v2)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

class ImageSearchDemo:
    def __init__(self):
        self.database = []
        print(f"Indexing images in {DATA_DIR}...")
        
        # 递归扫描目录
        for root, dirs, files in os.walk(DATA_DIR):
            for filename in files:
                if filename.endswith((".jpg", ".jpeg", ".png")):
                    path = os.path.join(root, filename)
                    
                    # 从路径中提取分类和品种信息
                    # 路径格式: demo_data/dogs/golden_retriever/1.jpg
                    parts = path.split(os.sep)
                    if len(parts) >= 3:
                        category = parts[-3] # dogs 或 cats
                        breed = parts[-2]    # 品种名
                    else:
                        category = "unknown"
                        breed = "unknown"

                    print(f"Processing {category}/{breed}/{filename}...")
                    b64_data = encode_image(path)
                    embedding = get_embedding({"type": "image", "data": b64_data})
                    if embedding:
                        self.database.append({
                            "path": path,
                            "category": category,
                            "breed": breed,
                            "embedding": embedding
                        })
        print(f"Indexed {len(self.database)} images.")

    def search_by_text(self, text: str, top_k=3):
        """文搜图"""
        print(f"\n[Text Search] Query: '{text}'")
        query_embedding = get_embedding({"type": "text", "data": text})
        self._display_results(query_embedding, top_k)

    def search_by_image(self, image_path: str, top_k=3):
        """图搜图"""
        print(f"\n[Image Search] Query: {image_path}")
        b64_data = encode_image(image_path)
        query_embedding = get_embedding({"type": "image", "data": b64_data})
        self._display_results(query_embedding, top_k)

    def _display_results(self, query_embedding, top_k):
        if not query_embedding:
            print("Failed to get query embedding.")
            return

        results = []
        for item in self.database:
            score = cosine_similarity(query_embedding, item["embedding"])
            results.append((item, score))
        
        # 按分数排序
        results.sort(key=lambda x: x[1], reverse=True)
        
        print(f"{'Rank':<5} | {'Category':<10} | {'Breed':<20} | {'Score':<8}")
        print("-" * 55)
        for i in range(min(top_k, len(results))):
            item, score = results[i]
            print(f"{i+1:<5} | {item['category']:<10} | {item['breed']:<20} | {score:.4f}")

if __name__ == "__main__":
    # 确保服务已启动
    try:
        demo = ImageSearchDemo()
        
        # 演示 1: 按特定品种文搜图
        demo.search_by_text("a golden retriever dog")
        demo.search_by_text("a fluffy persian cat")
        demo.search_by_text("a husky with blue eyes")
        
        # 演示 2: 图搜图
        # 用金毛的图搜相似的图
        demo.search_by_image("demo_data/dogs/golden_retriever/1.jpg")
        
    except Exception as e:
        print(f"Demo failed: {e}")


