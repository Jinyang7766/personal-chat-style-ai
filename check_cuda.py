#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查CUDA和GPU环境
"""

import sys
import subprocess
import os

# 设置输出编码为UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

def check_system_cuda():
    """检查系统级别的CUDA"""
    print("="*60)
    print("检查系统CUDA环境")
    print("="*60)
    
    # 检查nvidia-smi命令
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ 检测到NVIDIA GPU:")
            print(result.stdout)
            return True
        else:
            print("❌ nvidia-smi命令执行失败")
            return False
    except FileNotFoundError:
        print("❌ 未找到nvidia-smi命令（可能未安装NVIDIA驱动）")
        return False
    except subprocess.TimeoutExpired:
        print("⚠️  nvidia-smi命令超时")
        return False
    except Exception as e:
        print(f"❌ 检查CUDA时出错: {e}")
        return False

def check_pytorch_cuda():
    """检查PyTorch的CUDA支持"""
    print("\n" + "="*60)
    print("检查PyTorch CUDA支持")
    print("="*60)
    
    try:
        import torch
        print(f"✅ PyTorch已安装: {torch.__version__}")
        
        cuda_available = torch.cuda.is_available()
        print(f"CUDA可用: {cuda_available}")
        
        if cuda_available:
            print(f"✅ CUDA版本: {torch.version.cuda}")
            print(f"✅ cuDNN版本: {torch.backends.cudnn.version()}")
            print(f"✅ GPU设备数量: {torch.cuda.device_count()}")
            
            for i in range(torch.cuda.device_count()):
                print(f"\nGPU {i}:")
                print(f"  名称: {torch.cuda.get_device_name(i)}")
                print(f"  内存: {torch.cuda.get_device_properties(i).total_memory / 1024**3:.2f} GB")
                print(f"  计算能力: {torch.cuda.get_device_properties(i).major}.{torch.cuda.get_device_properties(i).minor}")
            
            # 测试CUDA操作
            try:
                x = torch.randn(3, 3).cuda()
                print("\n✅ CUDA测试成功：可以在GPU上创建张量")
            except Exception as e:
                print(f"\n⚠️  CUDA测试失败: {e}")
        else:
            print("❌ CUDA不可用")
            print("可能的原因:")
            print("  1. 未安装CUDA版本的PyTorch")
            print("  2. CUDA驱动版本不匹配")
            print("  3. 系统没有NVIDIA GPU")
        
        return cuda_available
        
    except ImportError:
        print("❌ PyTorch未安装")
        print("\n安装PyTorch（CPU版本）:")
        print("  pip install torch")
        print("\n安装PyTorch（CUDA版本，推荐）:")
        print("  pip install torch --index-url https://download.pytorch.org/whl/cu118")
        return False

def main():
    """主函数"""
    print("\n" + "="*60)
    print("CUDA和GPU环境检查")
    print("="*60)
    
    # 检查系统CUDA
    system_cuda = check_system_cuda()
    
    # 检查PyTorch CUDA
    pytorch_cuda = check_pytorch_cuda()
    
    # 总结
    print("\n" + "="*60)
    print("检查总结")
    print("="*60)
    
    if system_cuda and pytorch_cuda:
        print("✅ 完美！系统有GPU且PyTorch支持CUDA，可以开始训练")
        print("\n建议:")
        print("  - 训练速度会很快")
        print("  - 可以使用较大的batch_size")
    elif system_cuda and not pytorch_cuda:
        print("⚠️  系统有GPU，但PyTorch不支持CUDA")
        print("\n解决方案:")
        print("  1. 卸载当前PyTorch: pip uninstall torch")
        print("  2. 安装CUDA版本: pip install torch --index-url https://download.pytorch.org/whl/cu118")
    elif not system_cuda and pytorch_cuda:
        print("⚠️  PyTorch支持CUDA，但系统未检测到GPU")
        print("\n可能的原因:")
        print("  - 未安装NVIDIA驱动")
        print("  - GPU未正确连接")
    else:
        print("❌ 系统没有GPU或CUDA支持")
        print("\n注意:")
        print("  - 可以使用CPU训练，但速度会很慢")
        print("  - 建议使用GPU进行训练")
    
    print("="*60)

if __name__ == '__main__':
    main()
