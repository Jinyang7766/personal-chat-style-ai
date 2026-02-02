#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
安装XTuner训练所需的所有依赖
"""

import subprocess
import sys
import os

# 设置输出编码为UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

def run_pip_install(packages, description):
    """运行pip安装命令"""
    print(f"\n{'='*60}")
    print(f"正在安装: {description}")
    print(f"{'='*60}")
    
    cmd = [sys.executable, '-m', 'pip', 'install'] + packages
    print(f"执行命令: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=False)
        if result.returncode == 0:
            print(f"✅ {description} 安装成功")
            return True
        else:
            print(f"❌ {description} 安装失败，返回码: {result.returncode}")
            return False
    except Exception as e:
        print(f"❌ 安装过程出错: {e}")
        return False

def main():
    """主函数"""
    print("="*60)
    print("XTuner训练依赖安装脚本")
    print("="*60)
    print("\n将安装以下依赖:")
    print("  1. PyTorch (CUDA版本)")
    print("  2. XTuner")
    print("  3. Transformers")
    print("  4. Datasets")
    print("  5. Accelerate")
    print("  6. 其他必要依赖")
    print("\n开始自动安装...")
    
    success_count = 0
    total_count = 0
    
    # 1. 安装PyTorch (CUDA版本)
    total_count += 1
    print("\n" + "="*60)
    print("步骤 1/6: 安装PyTorch (CUDA 11.8版本)")
    print("="*60)
    print("注意: 这将安装支持CUDA的PyTorch，文件较大，请耐心等待...")
    
    pytorch_packages = [
        'torch', 'torchvision', 'torchaudio',
        '--index-url', 'https://download.pytorch.org/whl/cu118'
    ]
    
    if run_pip_install(pytorch_packages, "PyTorch (CUDA版本)"):
        success_count += 1
    else:
        print("\n⚠️  PyTorch安装失败，尝试安装CPU版本...")
        if run_pip_install(['torch', 'torchvision', 'torchaudio'], "PyTorch (CPU版本)"):
            success_count += 1
            print("⚠️  已安装CPU版本，训练速度会较慢")
    
    # 2. 安装XTuner
    total_count += 1
    if run_pip_install(['xtuner'], "XTuner"):
        success_count += 1
    
    # 3. 安装Transformers
    total_count += 1
    if run_pip_install(['transformers'], "Transformers"):
        success_count += 1
    
    # 4. 安装Datasets
    total_count += 1
    if run_pip_install(['datasets'], "Datasets"):
        success_count += 1
    
    # 5. 安装Accelerate
    total_count += 1
    if run_pip_install(['accelerate'], "Accelerate"):
        success_count += 1
    
    # 6. 安装其他依赖
    total_count += 1
    other_packages = ['pandas', 'sentencepiece', 'protobuf']
    if run_pip_install(other_packages, "其他依赖 (pandas, sentencepiece, protobuf)"):
        success_count += 1
    
    # 总结
    print("\n" + "="*60)
    print("安装总结")
    print("="*60)
    print(f"成功安装: {success_count}/{total_count}")
    
    if success_count == total_count:
        print("\n✅ 所有依赖安装完成！")
        print("\n下一步:")
        print("  1. 运行 python check_cuda.py 验证CUDA是否可用")
        print("  2. 运行 python train_xtuner.py 开始训练")
    else:
        print(f"\n⚠️  有 {total_count - success_count} 个包安装失败")
        print("请检查错误信息，可能需要手动安装失败的包")
    
    print("="*60)

if __name__ == '__main__':
    main()
