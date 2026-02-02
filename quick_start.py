#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
XTuner快速开始脚本
一键完成数据转换和训练准备
"""

import os
import sys
import subprocess

# 设置输出编码为UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

def check_file_exists(filepath, description):
    """检查文件是否存在"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}不存在: {filepath}")
        return False

def run_step(step_num, description, script_path):
    """运行一个步骤"""
    print(f"\n{'='*60}")
    print(f"步骤 {step_num}: {description}")
    print(f"{'='*60}")
    
    if not os.path.exists(script_path):
        print(f"❌ 脚本不存在: {script_path}")
        return False
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            check=False
        )
        return result.returncode == 0
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        return False

def main():
    """主函数"""
    print("="*60)
    print("XTuner 快速开始")
    print("="*60)
    
    # 步骤1: 检查数据清洗文件
    print("\n检查必要文件...")
    if not check_file_exists('cleaned_conversations.jsonl', '清洗后的数据'):
        if not check_file_exists('clean_wechat_data.py', '数据清洗脚本'):
            print("\n❌ 请先确保数据清洗脚本存在")
            return
        
        print("\n需要先运行数据清洗...")
        response = input("是否现在运行数据清洗？(y/n): ").strip().lower()
        if response == 'y':
            if not run_step(1, "数据清洗", 'clean_wechat_data.py'):
                print("\n❌ 数据清洗失败")
                return
        else:
            print("请先运行: python clean_wechat_data.py")
            return
    
    # 步骤2: 转换数据格式
    if not check_file_exists('xtuner_train_data.jsonl', 'XTuner训练数据'):
        if not run_step(2, "数据格式转换", 'convert_to_xtuner_format.py'):
            print("\n❌ 数据格式转换失败")
            return
    
    # 步骤3: 检查配置文件
    if not check_file_exists('xtuner_config.py', 'XTuner配置文件'):
        print("\n❌ 配置文件不存在，请创建 xtuner_config.py")
        return
    
    # 步骤4: 检查依赖
    print("\n检查依赖...")
    try:
        import xtuner
        print(f"✅ XTuner已安装")
    except ImportError:
        print("❌ XTuner未安装")
        print("\n请运行以下命令安装依赖:")
        print("  pip install -r requirements.txt")
        print("  或")
        print("  pip install xtuner torch transformers")
        return
    
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ PyTorch已安装，CUDA可用")
        else:
            print("⚠️  PyTorch已安装，但CUDA不可用（将使用CPU，速度较慢）")
    except ImportError:
        print("❌ PyTorch未安装")
        return
    
    # 步骤5: 准备完成
    print("\n" + "="*60)
    print("✅ 准备工作完成！")
    print("="*60)
    print("\n现在可以开始训练了:")
    print("\n方法1: 使用Python脚本")
    print("  python train_xtuner.py")
    print("\n方法2: 使用命令行（Linux/Mac）")
    print("  bash train.sh")
    print("\n方法3: 使用命令行（Windows）")
    print("  train.bat")
    print("\n方法4: 直接使用XTuner命令")
    print("  xtuner train xtuner_config.py")
    print("\n训练后的模型将保存在: ./work_dirs/")
    print("="*60)

if __name__ == '__main__':
    main()
