# 依赖安装指南

## 自动安装（推荐）

### Windows用户
直接运行批处理文件：
```bash
install.bat
```

### 或使用Python脚本
```bash
python install_dependencies.py
```

## 手动安装步骤

如果自动安装遇到问题，可以手动逐步安装：

### 1. 安装PyTorch (CUDA版本)
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**注意**: 
- 如果你的CUDA版本是12.1，使用: `--index-url https://download.pytorch.org/whl/cu121`
- 如果只有CPU，使用: `pip install torch torchvision torchaudio`

### 2. 安装XTuner
```bash
pip install xtuner
```

### 3. 安装其他依赖
```bash
pip install transformers datasets accelerate pandas sentencepiece protobuf
```

## 验证安装

安装完成后，运行以下命令验证：

```bash
python check_cuda.py
```

应该看到：
- ✅ PyTorch已安装
- ✅ CUDA可用
- ✅ GPU信息显示

## 安装时间估算

- PyTorch (CUDA版本): 约5-15分钟（取决于网速）
- XTuner: 约2-5分钟
- 其他依赖: 约2-5分钟

**总计**: 约10-25分钟

## 常见问题

### Q: 安装PyTorch时提示网络错误
A: 可以尝试使用国内镜像源：
```bash
pip install torch torchvision torchaudio -i https://pypi.tuna.tsinghua.edu.cn/simple
```
但注意：镜像源可能没有CUDA版本，建议使用官方源。

### Q: 安装XTuner时提示依赖冲突
A: 尝试升级pip：
```bash
python -m pip install --upgrade pip
```

### Q: 安装后CUDA仍然不可用
A: 检查：
1. 是否安装了CUDA版本的PyTorch（不是CPU版本）
2. CUDA驱动是否正确安装
3. 运行 `python check_cuda.py` 查看详细错误信息

## 下一步

安装完成后，可以：
1. 运行 `python check_cuda.py` 验证环境
2. 运行 `python train_xtuner.py` 开始训练
