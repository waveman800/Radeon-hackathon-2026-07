#!/bin/bash
# ============================================
# Embedding API ROCm 部署安装脚本
# 适配 AMD GPU (CDNA3 / RDNA 等)
# ============================================

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info()    { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn()    { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error()   { echo -e "${RED}[ERROR]${NC} $1"; }

# ============================================
# 镜像配置（可切换多种国内/国外镜像源）
# ============================================
# 切换方式（按优先级）：
#   1. 命令行参数：./install-rocm.sh --mirror aliyun
#   2. 环境变量：   MIRROR_TYPE=aliyun ./install-rocm.sh
#   3. 直接修改下方 MIRROR_TYPE 变量
#
# 可选值: tsinghua(默认) | aliyun | ustc | sjtu | tencent | huawei | official
# 特殊值: offline （跳过 torch 安装，假设已装好）

MIRROR_TYPE="${MIRROR_TYPE:-tsinghua}"
ROCM_VERSION="${ROCM_VERSION:-6.2}"
PIP_TIMEOUT="${PIP_TIMEOUT:-300}"

# ---------- 国内/国外 PyPI 镜像 ----------
declare -A MIRROR_PYPI=(
    ["tsinghua"]="https://pypi.tuna.tsinghua.edu.cn/simple"
    ["aliyun"]="https://mirrors.aliyun.com/pypi/simple"
    ["ustc"]="https://mirrors.ustc.edu.cn/pypi/web/simple"
    ["sjtu"]="https://mirror.sjtu.edu.cn/pypi/web/simple"
    ["tencent"]="https://mirrors.cloud.tencent.com/pypi/simple"
    ["huawei"]="https://repo.huaweicloud.com/repository/pypi/simple"
    ["douban"]="https://pypi.doubanio.com/simple"
    ["official"]="https://pypi.org/simple"
)

# ---------- PyTorch ROCm 镜像（torch / torchvision / torchaudio）----------
# 国内对 download.pytorch.org 的镜像支持有限：
#   - aliyun / huawei / sjtu 等通常只镜像 cu* (CUDA) wheels，rocm 较少
#   - 找不到 rocm wheels 时会回退到官方源
declare -A MIRROR_TORCH=(
    ["tsinghua"]="https://mirrors.aliyun.com/pytorch-wheels/rocm${ROCM_VERSION}"
    ["aliyun"]="https://mirrors.aliyun.com/pytorch-wheels/rocm${ROCM_VERSION}"
    ["ustc"]="https://mirrors.ustc.edu.cn/pytorch-wheels/rocm${ROCM_VERSION}"
    ["sjtu"]="https://mirror.sjtu.edu.cn/pytorch-wheels/rocm${ROCM_VERSION}"
    ["tencent"]="https://mirrors.cloud.tencent.com/pytorch-wheels/rocm${ROCM_VERSION}"
    ["huawei"]="https://repo.huaweicloud.com/pytorch-wheels/rocm${ROCM_VERSION}"
    ["official"]="https://download.pytorch.org/whl/rocm${ROCM_VERSION}"
)

# ---------- 命令行参数解析 ----------
while [[ $# -gt 0 ]]; do
    case "$1" in
        --mirror|-m)
            MIRROR_TYPE="$2"
            shift 2
            ;;
        --mirror=*)
            MIRROR_TYPE="${1#*=}"
            shift
            ;;
        --timeout)
            PIP_TIMEOUT="$2"
            shift 2
            ;;
        --skip-torch)
            SKIP_TORCH=1
            shift
            ;;
        --skip-deps)
            SKIP_DEPS=1
            shift
            ;;
        --skip-model)
            SKIP_MODEL=1
            shift
            ;;
        --help|-h)
            echo "用法: $0 [选项]"
            echo ""
            echo "选项:"
            echo "  --mirror, -m <name>   选择镜像源 (tsinghua|aliyun|ustc|sjtu|tencent|huawei|official)"
            echo "  --timeout <sec>       pip 超时秒数 (默认 300)"
            echo "  --skip-torch          跳过 torch 安装"
            echo "  --skip-deps           跳过其他依赖安装"
            echo "  --skip-model          跳过模型下载"
            echo "  --help, -h            显示帮助"
            echo ""
            echo "示例:"
            echo "  $0 --mirror aliyun"
            echo "  MIRROR_TYPE=sjtu $0"
            exit 0
            ;;
        *)
            log_warn "未知参数: $1"
            shift
            ;;
    esac
done

# 解析最终使用的镜像
PIP_INDEX_OTHER="${MIRROR_PYPI[$MIRROR_TYPE]:-}"
PIP_INDEX_TORCH="${MIRROR_TORCH[$MIRROR_TYPE]:-}"

if [ -z "$PIP_INDEX_OTHER" ]; then
    log_error "未知的镜像类型: $MIRROR_TYPE"
    log_error "可选: tsinghua aliyun ustc sjtu tencent huawei douban official"
    exit 1
fi
if [ -z "$PIP_INDEX_TORCH" ]; then
    log_error "该镜像类型 '$MIRROR_TYPE' 不支持 PyTorch ROCm 安装"
    log_error "请使用: official 或 aliyun"
    exit 1
fi

# 项目根目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "============================================"
echo "  Embedding API ROCm 部署脚本"
echo "============================================"
echo "项目目录:   $SCRIPT_DIR"
echo "镜像源:     $MIRROR_TYPE"
echo "  - PyPI:    $PIP_INDEX_OTHER"
echo "  - PyTorch: $PIP_INDEX_TORCH"
echo "ROCm 版本:  ${ROCM_VERSION}"
echo "============================================"
echo

# 1. 检查 ROCm 环境
log_info "[1/6] 检查 ROCm 环境..."
if ! command -v rocm-smi &> /dev/null; then
    log_error "未检测到 rocm-smi，请先安装 ROCm 驱动"
    exit 1
fi
if [ ! -e /dev/kfd ]; then
    log_error "未检测到 /dev/kfd，请确认已加载 amdgpu 内核模块"
    exit 1
fi
log_info "ROCm 环境正常 ✓"
echo

# 2. 检测 GPU 架构，提示 HSA_OVERRIDE_GFX_VERSION
log_info "[2/6] 检测 AMD GPU 架构..."
GPU_ID=$(rocm-smi --showid 2>/dev/null | grep "Device ID" | head -1 | awk '{print $NF}')
log_info "检测到 GPU Device ID: ${GPU_ID:-未知}"

case "$GPU_ID" in
    0x740c|0x740f|0x7410)
        GFX_VERSION="9.4.2"  # MI210/MI250
        GPU_FAMILY="CDNA2"
        ;;
    0x7380|0x7388|0x738c|0x738e|0x73bf)
        GFX_VERSION="9.4.0"  # MI100
        GPU_FAMILY="CDNA"
        ;;
    0x7448|0x744a|0x744b|0x744c)
        GFX_VERSION="9.5.0"  # MI300X / MI325X
        GPU_FAMILY="CDNA3"
        ;;
    0x73a3|0x73a4|0x73a5|0x73ab|0x73bf)
        GFX_VERSION="10.3.0" # RDNA2 (RX 6000)
        GPU_FAMILY="RDNA2"
        ;;
    0x7440|0x7441|0x744c|0x7480)
        GFX_VERSION="11.0.0" # RDNA3 (RX 7000)
        GPU_FAMILY="RDNA3"
        ;;
    *)
        GFX_VERSION="10.3.0" # 默认 RDNA2
        GPU_FAMILY="UNKNOWN"
        log_warn "未识别的 GPU ID，使用默认 gfx $GFX_VERSION"
        ;;
esac
log_info "GPU 家族: $GPU_FAMILY，推荐 gfx 版本: $GFX_VERSION"
echo

# 3. 安装 PyTorch ROCm
if [ "${SKIP_TORCH:-0}" = "1" ]; then
    log_warn "[3/6] 跳过 PyTorch 安装 (--skip-torch)"
else
    log_info "[3/6] 安装 PyTorch (ROCm ${ROCM_VERSION})..."
    log_info "  torch 源: $PIP_INDEX_TORCH"

    # 第一次尝试：使用选定镜像
    if pip3 install --no-cache-dir \
        --index-url "$PIP_INDEX_TORCH" \
        --extra-index-url "$PIP_INDEX_OTHER" \
        --timeout "$PIP_TIMEOUT" \
        torch torchvision torchaudio 2>&1 | tee /tmp/pip_torch.log | tail -5; then
        log_info "PyTorch ROCm 安装完成 ✓"
    else
        # 回退：使用官方源
        log_warn "镜像源 $MIRROR_TYPE 不可用或无 ROCm wheels，回退到官方源..."
        pip3 install --no-cache-dir \
            --index-url "https://download.pytorch.org/whl/rocm${ROCM_VERSION}" \
            --timeout "$PIP_TIMEOUT" \
            torch torchvision torchaudio
        log_info "PyTorch ROCm 安装完成（使用官方源）✓"
    fi
fi
echo

# 4. 安装其他依赖
if [ "${SKIP_DEPS:-0}" = "1" ]; then
    log_warn "[4/6] 跳过其他依赖安装 (--skip-deps)"
else
    log_info "[4/6] 安装其他 Python 依赖..."
    log_info "  源: $PIP_INDEX_OTHER"
    pip3 install --no-cache-dir \
        -i "$PIP_INDEX_OTHER" \
        --timeout "$PIP_TIMEOUT" \
        -r requirements.txt
    log_info "依赖安装完成 ✓"
fi
echo

# 5. 配置 .env
log_info "[5/6] 配置 .env 文件..."
if [ ! -f .env ]; then
    cp .env.example .env
    log_info "已从 .env.example 创建 .env"
fi

# 替换 DEVICE 为 hip
if grep -q "^DEVICE=" .env; then
    sed -i 's/^DEVICE=.*/DEVICE=hip/' .env
else
    echo "DEVICE=hip" >> .env
fi

# 替换 HSA_OVERRIDE_GFX_VERSION
if grep -q "^HSA_OVERRIDE_GFX_VERSION=" .env; then
    sed -i "s/^HSA_OVERRIDE_GFX_VERSION=.*/HSA_OVERRIDE_GFX_VERSION=${GFX_VERSION}/" .env
else
    echo "HSA_OVERRIDE_GFX_VERSION=${GFX_VERSION}" >> .env
fi

# 设置模型路径
if ! grep -q "^MODEL_PATH=" .env; then
    echo "MODEL_PATH=/app/models/Qwen3-VL-Embedding-2B" >> .env
fi

log_info ".env 配置完成 ✓"
log_info "  DEVICE=hip"
log_info "  HSA_OVERRIDE_GFX_VERSION=${GFX_VERSION}"
echo

# 6. 下载模型（可选）
if [ "${SKIP_MODEL:-0}" = "1" ]; then
    log_warn "[6/6] 跳过模型下载 (--skip-model)"
elif [ -d "models/Qwen3-VL-Embedding-2B" ] && [ "$(ls -A models/Qwen3-VL-Embedding-2B 2>/dev/null)" ]; then
    log_warn "[6/6] 模型目录已存在，跳过下载"
else
    log_info "[6/6] 下载 Qwen3-VL-Embedding-2B 模型..."
    read -p "是否现在下载模型？约 4.5GB (y/N): " DOWNLOAD_MODEL
    if [[ "$DOWNLOAD_MODEL" =~ ^[Yy]$ ]]; then
        python3 download-model.py
        log_info "模型下载完成 ✓"
    else
        log_warn "跳过模型下载，请稍后手动执行: python3 download-model.py"
    fi
fi
echo

# 验证
log_info "============================================"
log_info "  安装完成！下一步操作："
log_info "============================================"
echo
echo "1. 验证 PyTorch + ROCm："
echo "   python3 -c \"import torch; print('CUDA available:', torch.cuda.is_available()); print('Device count:', torch.cuda.device_count())\""
echo
echo "2. 启动服务："
echo "   python3 embedding.py"
echo
echo "3. 查看 .env 当前配置："
echo "   cat .env | grep -E 'DEVICE|HSA|MODEL_PATH'"
echo
echo "4. 测试 API："
echo "   curl http://localhost:6008/health"
echo
log_warn "注意：当前 sandbox 默认禁止访问 /dev/kfd 和 /dev/dri"
log_warn "如需 GPU 加速，请在 IDE 设置中放开设备访问"
echo
