#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
安装依赖并开始训练
"""

import subprocess
import sys
import os

def check_and_install():
    """检查并安装依赖"""
    print("="*60)
    print("检查并安装XTuner训练依赖")
    print("="*60)
    
    # 检查PyTorch
    try:
        import torch
        print(f"✅ PyTorch已安装: {torch.__version__}")
        if torch.cuda.is_available():
            print(f"✅ CUDA可用: {torch.cuda.get_device_name(0)}")
        else:
            print("⚠️  CUDA不可用，将使用CPU训练（速度很慢）")
    except ImportError:
        print("❌ PyTorch未安装，正在安装...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'torch', '--index-url', 'https://download.pytorch.org/whl/cu118'], check=False)
    
    # 检查XTuner
    try:
        import xtuner
        print(f"✅ XTuner已安装: {xtuner.__version__}")
    except ImportError:
        print("❌ XTuner未安装，正在安装...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'xtuner'], check=False)
    
    # 检查其他依赖
    try:
        import transformers
        print(f"✅ transformers已安装")
    except ImportError:
        print("正在安装transformers...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'transformers'], check=False)
    
    try:
        import datasets
        print(f"✅ datasets已安装")
    except ImportError:
        print("正在安装datasets...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'datasets'], check=False)
    
    print("\n" + "="*60)
    print("依赖检查完成！")
    print("="*60)

if __name__ == '__main__':
    check_and_install()
