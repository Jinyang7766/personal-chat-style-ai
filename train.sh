#!/bin/bash
# XTuner训练脚本（Linux/Mac）

echo "=========================================="
echo "XTuner 本地训练脚本"
echo "=========================================="

# 检查数据文件
if [ ! -f "xtuner_train_data.jsonl" ]; then
    echo "错误: 训练数据文件不存在"
    echo "请先运行: python convert_to_xtuner_format.py"
    exit 1
fi

# 检查配置文件
if [ ! -f "xtuner_config.py" ]; then
    echo "错误: 配置文件不存在"
    exit 1
fi

# 开始训练
echo "开始训练..."
echo "配置文件: xtuner_config.py"
echo "训练数据: xtuner_train_data.jsonl"
echo ""

# 使用xtuner命令训练
xtuner train xtuner_config.py

echo ""
echo "训练完成！模型保存在 ./work_dirs/ 目录"
