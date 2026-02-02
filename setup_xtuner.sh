#!/bin/bash
# XTuner环境设置脚本

echo "=========================================="
echo "XTuner 环境设置"
echo "=========================================="

# 检查Python
if ! command -v python &> /dev/null; then
    echo "错误: 未找到Python，请先安装Python 3.8+"
    exit 1
fi

echo "Python版本: $(python --version)"

# 安装依赖
echo ""
echo "安装依赖..."
pip install -r requirements.txt

# 检查XTuner安装
echo ""
echo "检查XTuner安装..."
python -c "import xtuner; print(f'XTuner版本: {xtuner.__version__}')" 2>/dev/null || {
    echo "XTuner安装失败，请手动安装: pip install xtuner"
    exit 1
}

# 检查CUDA
echo ""
echo "检查CUDA..."
python -c "import torch; print(f'PyTorch版本: {torch.__version__}'); print(f'CUDA可用: {torch.cuda.is_available()}')" 2>/dev/null || {
    echo "PyTorch未安装"
}

echo ""
echo "=========================================="
echo "环境设置完成！"
echo "=========================================="
echo ""
echo "下一步:"
echo "1. 运行数据转换: python convert_to_xtuner_format.py"
echo "2. 开始训练: python train_xtuner.py 或 xtuner train xtuner_config.py"
