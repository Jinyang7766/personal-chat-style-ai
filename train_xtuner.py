#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
XTuner训练脚本
用于在本地训练微调模型
"""

import os
import sys
import subprocess
import json

# 设置输出编码为UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

def check_dependencies():
    """检查必要的依赖是否安装"""
    print("检查依赖...")
    try:
        import xtuner
        print(f"✅ XTuner已安装: {xtuner.__version__}")
    except ImportError:
        print("❌ XTuner未安装")
        print("请运行: pip install xtuner")
        return False
    
    try:
        import torch
        print(f"✅ PyTorch已安装: {torch.__version__}")
        if torch.cuda.is_available():
            print(f"✅ CUDA可用: {torch.cuda.get_device_name(0)}")
        else:
            print("⚠️  CUDA不可用，将使用CPU训练（速度较慢）")
    except ImportError:
        print("❌ PyTorch未安装")
        return False
    
    return True

def check_data_file():
    """检查训练数据文件是否存在"""
    data_file = 'xtuner_train_data.jsonl'
    if not os.path.exists(data_file):
        print(f"❌ 训练数据文件不存在: {data_file}")
        print("请先运行 convert_to_xtuner_format.py 生成训练数据")
        return False
    
    # 检查数据文件是否为空
    with open(data_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        if len(lines) == 0:
            print(f"❌ 训练数据文件为空: {data_file}")
            return False
        print(f"✅ 训练数据文件存在，包含 {len(lines)} 条数据")
    
    return True

def train_model():
    """运行XTuner训练"""
    print("\n" + "="*60)
    print("开始XTuner训练")
    print("="*60)
    
    config_file = 'xtuner_config.py'
    if not os.path.exists(config_file):
        print(f"❌ 配置文件不存在: {config_file}")
        return False
    
    # 构建训练命令
    # XTuner使用命令行工具进行训练
    # 方法1: 使用xtuner命令（如果已安装）
    # 方法2: 使用python -m xtuner.tools.train
    try:
        # 先尝试使用xtuner命令
        result = subprocess.run(['xtuner', '--version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            cmd = ['xtuner', 'train', config_file]
        else:
            raise FileNotFoundError
    except (FileNotFoundError, subprocess.TimeoutExpired):
        # 如果xtuner命令不可用，使用python模块方式
        cmd = [sys.executable, '-m', 'xtuner.tools.train', config_file]
    
    print(f"\n执行命令: {' '.join(cmd)}")
    print("\n开始训练...")
    print("提示: 训练过程可能需要较长时间，请耐心等待")
    print("提示: 训练日志会显示在下方\n")
    
    try:
        # 运行训练命令
        result = subprocess.run(cmd, check=False)
        
        if result.returncode == 0:
            print("\n" + "="*60)
            print("✅ 训练完成！")
            print("="*60)
            print("\n模型文件保存在: ./work_dirs/")
            print("可以使用以下方式加载微调后的模型:")
            print("  from transformers import AutoModelForCausalLM, AutoTokenizer")
            print("  model = AutoModelForCausalLM.from_pretrained('./work_dirs/...')")
            return True
        else:
            print("\n❌ 训练失败，请检查错误信息")
            return False
            
    except KeyboardInterrupt:
        print("\n\n⚠️  训练被用户中断")
        return False
    except Exception as e:
        print(f"\n❌ 训练过程出错: {e}")
        return False

def main():
    """主函数"""
    print("="*60)
    print("XTuner本地训练脚本")
    print("="*60)
    
    # 检查依赖
    if not check_dependencies():
        print("\n请先安装必要的依赖:")
        print("  pip install xtuner")
        print("  pip install torch transformers")
        return
    
    # 检查数据文件
    if not check_data_file():
        print("\n请先运行数据转换脚本:")
        print("  python convert_to_xtuner_format.py")
        return
    
    # 确认开始训练
    print("\n准备开始训练...")
    print("配置文件: xtuner_config.py")
    print("训练数据: xtuner_train_data.jsonl")
    print("\n注意: 训练可能需要较长时间，请确保:")
    print("  1. 有足够的GPU内存（建议至少8GB）")
    print("  2. 有足够的磁盘空间保存模型")
    print("  3. 训练过程不要中断")
    
    response = input("\n是否开始训练？(y/n): ").strip().lower()
    if response != 'y':
        print("训练已取消")
        return
    
    # 开始训练
    train_model()

if __name__ == '__main__':
    main()
